"""The page in a real browser. make check opens it and fails on problems; make look saves screenshots.

make check runs check_page() through validate.py. It serves site/ on this computer, starts headless
Chrome or Chromium and uses the page as a runner would: at iPhone, iPad and desktop size, in light
and dark. It fails when:

- the console shows an error, a script breaks, or a file does not load
- a section is missing or empty, or a tab does not open its view
- the countdown, the weeks to go or the plan month differ from scripts/common.py
- the page scrolls sideways, or the tab bar covers the end of the page
- a link to a place on the page does not show that place
- a tab, button or other control is smaller than 44 px, too small for a thumb
- a chart is shrunk or stretched, so its text gets too small or too big
- the back button, the theme button or a broken address does not work

make look PAGE=lesson-05 saves screenshots of one address, as a runner sees it: iPhone size in light
and dark, and desktop size. They go to a folder outside the repo. Open them and read them.

Only the Python standard library is used. The browser is driven with its DevTools protocol over a
pipe, so there is nothing to install but Chrome or Chromium: no npm, no Playwright.
"""

from __future__ import annotations

import base64
import contextlib
import functools
import http.server
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Iterator
from pathlib import Path

from common import SECTIONS, SITE, days_to_race, plan_month

# Chrome or Chromium, in the order we look for them. CHROME=/path/to/chrome picks one by hand.
BROWSERS = [
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]
FLAGS = [
    "--headless",
    "--remote-debugging-pipe",
    # The browser opens only our own page, on this computer. Containers often have no sandbox.
    "--no-sandbox",
    "--no-proxy-server",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    "--disable-extensions",
    "--disable-background-networking",
    "--disable-component-update",
    "--no-first-run",
    "--no-default-browser-check",
    "--hide-scrollbars",
    "--mute-audio",
]
# The browser reads commands on file 3 and writes answers on file 4. This small program puts the
# ends of our two pipes there, then turns into the browser.
LAUNCHER = (
    "import os, sys; os.dup2(int(sys.argv[1]), 3); os.dup2(int(sys.argv[2]), 4); "
    "os.execv(sys.argv[3], sys.argv[3:])"
)

# Where make check opens the page: name, width, height, touch screen, themes. The runner's iPhone first.
SIZES = [
    ("iPhone", 390, 844, True, ("light", "dark")),
    ("small iPhone", 320, 568, True, ("light",)),
    ("iPad", 820, 1180, True, ("dark",)),
    ("desktop", 1280, 800, False, ("light", "dark")),
]
# What make look shows: the runner's iPhone in light and dark, and a desktop.
SHOTS = [
    ("iPhone", 390, 844, True, "light"),
    ("iPhone", 390, 844, True, "dark"),
    ("desktop", 1280, 800, False, "light"),
]
TAP = 44  # px: the smallest control a thumb can hit (docs/DESIGN_SYSTEM.md, "Shape")
# What a runner taps. A link inside a sentence is left out: it cannot be 44 px high.
CONTROLS = (
    "button, summary, input, select, textarea, .tabs a, .brand, .row.has-link, .lesson-row.ready, "
    ".lesson-up a, .lesson-back a"
)
QUIET = 0.25  # s with no news from the browser before a loaded page counts as ready
BROKEN_ADDRESS = "%E0%A4%A"  # a link that a chat app cut short in the middle of a letter

# Two frames: enough for the page to draw, and for charts to draw again at their new width.
FRAMES = "new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))"

# Shared by the scripts below: what shows, which controls are too small, which charts are drawn at the
# wrong size. A chart drawn at the wrong width shrinks or stretches, and its text with it.
MEASURE = """
  const doc = document.documentElement;
  const visible = (el) => Boolean(el) && el.getClientRects().length > 0;
  const named = (el) => (el.labels && el.labels.length ? el.labels[0] : el).textContent.trim();
  const label = (el) => `"${(named(el) || el.getAttribute("aria-label") || el.id).slice(0, 40)}"`;
  const small = (root) => [...root.querySelectorAll(CONTROLS)].filter(visible)
    .map((el) => [el, el.getBoundingClientRect()])
    .filter(([, box]) => box.width < TAP - 0.5 || box.height < TAP - 0.5)
    .map(([el, box]) => [label(el), Math.round(box.width), Math.round(box.height)]);
  const charts = (root) => [...root.querySelectorAll(".chart svg")].filter(visible)
    .map((svg) => [svg.parentElement.id || "a chart", svg.viewBox.baseVal, svg.getBoundingClientRect()])
    .map(([id, view, box]) => [id, view && view.width ? box.width / view.width : 1])
    .filter(([, scale]) => scale < 0.95 || scale > 1.01);
""".replace("CONTROLS", json.dumps(CONTROLS)).replace("TAP", str(TAP))

# What the runner sees now. Runs in the page after each step.
SNAPSHOT = """(async () => {
  MEASURE
  await FRAMES;
  const text = (id) => (document.getElementById(id) || { textContent: "" }).textContent.trim();
  const sections = [...document.querySelectorAll("main > section")];
  const shown = sections.filter(visible);
  const focus = document.activeElement;
  const focusIn = focus && /^H[1-4]$/.test(focus.tagName) ? focus.closest("main > section") : null;
  return {
    hash: location.hash,
    title: document.title,
    y: Math.round(window.scrollY),
    sideways: doc.scrollWidth - doc.clientWidth,
    sections: sections.map((s) => s.id),
    views: Object.fromEntries(sections.map((s) => [s.id, s.dataset.view || ""])),
    shown: shown.map((s) => s.id),
    empty: shown.filter((s) => !s.innerText.trim()).map((s) => s.id),
    current: [...document.querySelectorAll(".tabs a[aria-current]")].map((a) => a.getAttribute("href")),
    focus: focusIn ? focusIn.id : "",
    small: small(document),
    charts: charts(document),
    today: [text("top-days"), text("top-weeks"), text("top-phase")],
  };
})()""".replace("MEASURE", MEASURE).replace("FRAMES", FRAMES)

# The middle of an element, if a finger can reach it there: on screen, and not covered by something else.
TAP_POINT = """((selector) => {
  const el = document.querySelector(selector);
  if (!el) return null;
  const box = el.getBoundingClientRect();
  const x = box.left + box.width / 2;
  const y = box.top + box.height / 2;
  if (!box.width || !box.height || x < 0 || y < 0 || x > innerWidth || y > innerHeight) return null;
  const hit = document.elementFromPoint(x, y);
  return hit && el.contains(hit) ? [x, y] : null;
})"""

# Scroll to the end of the page. Returns how many px of the last line the tab bar covers there.
COVERED = """(async () => {
  window.scrollTo(0, document.documentElement.scrollHeight);
  await FRAMES;
  const bar = document.querySelector(".tabs");
  const end = document.querySelector(".site-foot");
  if (!bar || !end || getComputedStyle(bar).position !== "fixed") return 0;
  const last = (end.lastElementChild || end).getBoundingClientRect();
  return Math.round(last.bottom - bar.getBoundingClientRect().top);
})()""".replace("FRAMES", FRAMES)

# The back button. Returns the address it went back to.
BACK = """new Promise((done) => {
  addEventListener("hashchange", () => done(location.hash), { once: true });
  setTimeout(() => done(null), 3000);
  history.back();
})"""

# Follow every link to a place on the page. The place must show, and the page must not scroll sideways.
# A lesson or a finding opens on its own: its controls and charts are measured too.
LINKS = """(async () => {
  MEASURE
  const seen = new Set();
  const found = { missing: [], sideways: 0, hash: "", empty: [], small: [], charts: [] };
  for (const link of document.querySelectorAll('a[href^="#"]')) {
    const href = link.getAttribute("href");
    if (seen.has(href)) continue;
    seen.add(href);
    link.click();
    let id = href.slice(1);
    try { id = decodeURIComponent(id); } catch (error) { /* keep it as it is */ }
    const target = document.getElementById(id);
    // A lesson that is not ready yet opens the list of lessons.
    const lesson = /^lesson-\\d+$/.test(id);
    const ok = target ? visible(target) : lesson && visible(document.getElementById("guide"));
    if (!ok) found.missing.push(href);
    if (ok && target && target.matches("article")) {
      await FRAMES;
      found.small.push(...small(target).map(([name, w, h]) => [`${name} in ${href}`, w, h]));
      found.charts.push(...charts(target));
    }
    if (doc.scrollWidth > doc.clientWidth && !found.sideways) {
      found.sideways = doc.scrollWidth - doc.clientWidth;
      found.hash = href;
    }
  }
  return found;
})()""".replace("MEASURE", MEASURE).replace("FRAMES", FRAMES)

# After a tap on the theme button: the page colour and the colours of the Safari bar.
THEME = """(async () => {
  await FRAMES;
  const bars = [...document.querySelectorAll('meta[name="theme-color"]')].map((meta) => meta.content);
  return [getComputedStyle(document.body).backgroundColor, ...bars];
})()""".replace("FRAMES", FRAMES)


class BrowserProblem(Exception):
    """The browser could not start, stopped, or did not answer in time."""


NO_BROWSER = "no Chrome or Chromium found to open the page. Install one, or set CHROME=/path/to/chrome"


def find_browser() -> str | None:
    """The path of Chrome or Chromium, or None. A name is looked up on the PATH, a full path is used as is."""
    for name in [os.environ["CHROME"]] if os.environ.get("CHROME") else BROWSERS:
        path = shutil.which(name)
        if path:
            return path
    return None


def no_browser() -> str:
    wanted = os.environ.get("CHROME")
    return f"CHROME={wanted} is not a program that can run" if wanted else NO_BROWSER


class Browser:
    """Headless Chrome, run with the DevTools protocol: JSON messages over a pipe, each ending in a 0 byte."""

    def __init__(self, binary: str) -> None:
        self.home = tempfile.mkdtemp(prefix="road-to-utrecht-browser-")
        self.log = Path(self.home) / "browser.log"
        command_end, self.commands = os.pipe()
        self.answers, answer_end = os.pipe()
        args = [binary, *FLAGS, f"--user-data-dir={self.home}/profile", "about:blank"]
        with self.log.open("wb") as log:
            self.process = subprocess.Popen(
                [sys.executable, "-c", LAUNCHER, str(command_end), str(answer_end), *args],
                pass_fds=(command_end, answer_end),
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
            )
        os.close(command_end)
        os.close(answer_end)
        self.buffer = b""
        self.last_id = 0
        self.events: list[dict] = []

    def __enter__(self) -> Browser:
        return self

    def __exit__(self, *_) -> None:
        with contextlib.suppress(BrowserProblem, OSError):
            self.send("Browser.close", timeout=5)
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        os.close(self.commands)
        os.close(self.answers)
        shutil.rmtree(self.home, ignore_errors=True)

    def fail(self, text: str) -> BrowserProblem:
        """A problem with the last lines the browser printed, which often say why."""
        try:
            lines = [line for line in self.log.read_text(errors="replace").splitlines() if line.strip()]
        except OSError:
            lines = []
        said = f" The browser said: {' | '.join(lines[-3:])}" if lines else ""
        return BrowserProblem(text + "." + said)

    def read(self, deadline: float) -> dict | None:
        """The next message from the browser, or None if nothing comes before the deadline."""
        while b"\0" not in self.buffer:
            wait = deadline - time.monotonic()
            if wait <= 0 or not select.select([self.answers], [], [], wait)[0]:
                return None
            chunk = os.read(self.answers, 1 << 20)
            if not chunk:
                raise self.fail("The browser stopped")
            self.buffer += chunk
        message, _, self.buffer = self.buffer.partition(b"\0")
        return json.loads(message)

    def send(self, method: str, params: dict | None = None, session: str = "", timeout: float = 20) -> dict:
        """Send one command and return its answer. Events that come in meanwhile go to self.events."""
        self.last_id += 1
        message = {"id": self.last_id, "method": method, "params": params or {}}
        if session:
            message["sessionId"] = session
        data = json.dumps(message).encode() + b"\0"
        while data:
            data = data[os.write(self.commands, data) :]
        deadline = time.monotonic() + timeout
        while True:
            reply = self.read(deadline)
            if reply is None:
                raise self.fail(f"The browser did not answer {method} in {timeout} s")
            if reply.get("id") == self.last_id:
                if "error" in reply:
                    raise self.fail(f"{method} failed: {reply['error'].get('message')}")
                return reply.get("result", {})
            self.events.append(reply)

    def settle(self, session: str, since: int, timeout: float = 20) -> None:
        """Wait until the page has loaded, every file has come in, and the browser is quiet for a moment."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            message = self.read(min(deadline, time.monotonic() + QUIET))
            if message is not None:
                self.events.append(message)
                continue
            mine = [e for e in self.events[since:] if e.get("sessionId") == session]
            loaded = any(e.get("method") == "Page.loadEventFired" for e in mine)
            waiting = set()
            for event in mine:
                method, request = event.get("method"), event.get("params", {}).get("requestId")
                if method == "Network.requestWillBeSent":
                    waiting.add(request)
                elif method in ("Network.loadingFinished", "Network.loadingFailed"):
                    waiting.discard(request)
            if loaded and not waiting:
                return
        raise self.fail(f"The page did not finish loading in {timeout} s")


class Tab:
    """One page in a fresh browser profile: no saved theme, no history, nothing in the cache."""

    def __init__(self, browser: Browser, width: int, height: int, touch: bool, scheme: str) -> None:
        self.browser = browser
        self.width, self.touch = width, touch
        self.context = browser.send("Target.createBrowserContext")["browserContextId"]
        made = browser.send("Target.createTarget", {"url": "about:blank", "browserContextId": self.context})
        self.target = made["targetId"]
        attached = browser.send("Target.attachToTarget", {"targetId": self.target, "flatten": True})
        self.session = attached["sessionId"]
        self.since = len(browser.events)
        for domain in ("Page", "Runtime", "Log", "Network"):
            self.send(f"{domain}.enable")
        self.size(height)
        self.send("Emulation.setTouchEmulationEnabled", {"enabled": touch})
        # Reduced motion: no fade between views, so a screenshot never catches one half way.
        media = [
            {"name": "prefers-color-scheme", "value": scheme},
            {"name": "prefers-reduced-motion", "value": "reduce"},
        ]
        self.send("Emulation.setEmulatedMedia", {"features": media})

    def send(self, method: str, params: dict | None = None) -> dict:
        return self.browser.send(method, params, self.session)

    def size(self, height: int) -> None:
        metrics = {"width": self.width, "height": height, "deviceScaleFactor": 1, "mobile": self.touch}
        self.send("Emulation.setDeviceMetricsOverride", metrics)

    def open(self, url: str) -> None:
        since = len(self.browser.events)
        result = self.send("Page.navigate", {"url": url})
        if result.get("errorText"):
            raise self.browser.fail(f"Could not open {url}: {result['errorText']}")
        self.browser.settle(self.session, since)

    def js(self, expression: str):
        """Run JavaScript in the page and return its value. A promise is awaited."""
        params = {"expression": expression, "awaitPromise": True, "returnByValue": True}
        result = self.send("Runtime.evaluate", params)
        if "exceptionDetails" in result:
            details = result["exceptionDetails"]
            text = details.get("exception", {}).get("description") or details.get("text")
            raise self.browser.fail(f"A test script failed in the page: {text}")
        return result["result"].get("value")

    def tap(self, selector: str) -> bool:
        """Tap the middle of an element, like a finger. False if a finger cannot reach it there."""
        point = self.js(f"{TAP_POINT}({json.dumps(selector)})")
        if not point:
            return False
        for kind, buttons in (("mousePressed", 1), ("mouseReleased", 0)):
            event = {"type": kind, "x": point[0], "y": point[1], "button": "left", "buttons": buttons}
            self.send("Input.dispatchMouseEvent", {**event, "clickCount": 1})
        return True

    def screenshot(self, path: Path) -> None:
        """The whole page in one picture. The window grows as tall as the page, the tab bar at its end."""
        self.size(self.js("document.documentElement.scrollHeight"))
        self.js(FRAMES)
        path.write_bytes(base64.b64decode(self.send("Page.captureScreenshot", {"format": "png"})["data"]))

    def problems(self) -> list[str]:
        """Console errors, script errors and files that did not load, since this tab opened."""
        found, urls = [], {}
        for event in self.browser.events[self.since :]:
            if event.get("sessionId") != self.session:
                continue
            method, params = event.get("method"), event.get("params", {})
            if method == "Runtime.consoleAPICalled" and params.get("type") in ("error", "assert"):
                said = " ".join(str(a.get("value", a.get("description", ""))) for a in params.get("args", []))
                found.append(f"console error: {said.strip().splitlines()[0] if said.strip() else '?'}")
            elif method == "Runtime.exceptionThrown":
                details = params.get("exceptionDetails", {})
                said = details.get("exception", {}).get("description") or details.get("text", "")
                found.append(f"script error: {said.splitlines()[0] if said else '?'}")
            elif method == "Log.entryAdded" and params["entry"].get("level") == "error":
                if params["entry"].get("source") != "network":  # files are checked below
                    found.append(f"browser error: {params['entry'].get('text')}")
            elif method == "Network.requestWillBeSent":
                urls[params["requestId"]] = params["request"]["url"]
            elif method == "Network.loadingFailed":
                found.append(
                    f"{urls.get(params['requestId'], 'a file')} did not load ({params.get('errorText')})"
                )
            elif method == "Network.responseReceived" and params["response"]["status"] >= 400:
                found.append(f"{params['response']['url']} did not load ({params['response']['status']})")
        return list(dict.fromkeys(found))

    def close(self) -> None:
        self.browser.send("Target.closeTarget", {"targetId": self.target})
        self.browser.send("Target.disposeBrowserContext", {"browserContextId": self.context})


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_) -> None:
        pass


@contextlib.contextmanager
def serve() -> Iterator[str]:
    """Serve site/ on a free port of this computer, like make serve, while the block runs."""
    handler = functools.partial(Quiet, directory=str(SITE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.shutdown()
        server.server_close()


# The checks ----------------------------------------------------------------------------------


def plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def today_on_page() -> list[str]:
    """The countdown, the weeks to go and the plan month that the Today view must show, from common.py."""
    days, month = days_to_race(), plan_month()
    phase = f"{month['month']} · {month['phase']}"
    if days <= 0:
        return [
            "Today" if days == 0 else "Done",
            "Race day" if days == 0 else "The race is over. Well done.",
            phase,
        ]
    weeks, rest = divmod(days, 7)
    return [str(days), plural(weeks, "week") + (f" and {plural(rest, 'day')}" if rest else ""), phase]


def check_case(browser: Browser, base: str, size: tuple, scheme: str, first: bool) -> dict[str, str]:
    """Use the page at one size and in one theme, like a runner would. Returns each problem once."""
    _, width, height, touch, _ = size
    problems: dict[str, str] = {}

    def problem(text: str, key: str = "") -> None:
        problems.setdefault(key or text, text.replace(base, ""))

    def look_at(now: dict) -> None:
        if now["sideways"] > 0:
            where = now["hash"] or "the start"
            problem(f"the page scrolls sideways by {now['sideways']} px at {where}", "sideways")
        if now["empty"]:
            problem(f"section(s) {now['empty']} show nothing", "empty")
        for control, wide, high in now["small"]:
            problem(f"{control} is {wide} x {high} px. A control needs {TAP} x {TAP} px for a thumb", control)
        for chart, scale in now["charts"]:
            text = f"the chart in #{chart} is drawn at {scale:.0%} of its size. Draw it with drawAtWidth()"
            problem(text, chart)

    tab = Tab(browser, width, height, touch, scheme)
    try:
        before = today_on_page()
        tab.open(base)
        start = tab.js(SNAPSHOT)
        look_at(start)
        if start["sections"] != SECTIONS:
            problem(f"the sections are {start['sections']}, not {SECTIONS}")
        if start["today"] not in (before, today_on_page()):
            problem(f"the Today view shows {start['today']}, but scripts/common.py says {before}")

        # Tap each tab: its view shows, and only its view.
        tabs = tab.js("[...document.querySelectorAll('.tabs a')].map((a) => [a.hash, a.textContent.trim()])")
        for href, label in tabs:
            wanted = [sid for sid in start["sections"] if start["views"][sid] == href[1:]]
            if not tab.tap(f'.tabs a[href="{href}"]'):
                problem(f"the {label} tab cannot be tapped: it is off screen or covered")
                continue
            now = tab.js(SNAPSHOT)
            look_at(now)
            if now["hash"] != href or now["shown"] != wanted:
                problem(f"the {label} tab shows {now['shown']}, not its view {wanted}")
            if now["current"] != [href]:
                problem(f"after a tap on {label}, aria-current is on {now['current']}, not on {href}")
            if wanted and now["focus"] != wanted[0]:
                problem(f"after a tap on {label}, focus is not on the heading of the view")
            if now["y"] != 0:
                problem(f"the {label} view does not open at its top")
            if not (now["title"] == start["title"] if href == tabs[0][0] else label in now["title"]):
                problem(f"after a tap on {label}, the page title is '{now['title']}'")

        # At the end of the last view: the tab bar covers nothing, and a tap on its tab goes back to the top.
        covered = tab.js(COVERED)
        if covered > 0:
            problem(f"the tab bar covers the end of the page by {covered} px")
        tab.tap(f'.tabs a[href="{tabs[-1][0]}"]')
        if tab.js(SNAPSHOT)["y"] != 0:
            problem("a tap on the tab you are on does not go back to the top of its view")

        back = tab.js(BACK)
        now = tab.js(SNAPSHOT)
        if len(tabs) > 1 and (back != tabs[-2][0] or now["hash"] != tabs[-2][0]):
            problem(f"the back button goes to {back}, not to the view before, {tabs[-2][0]}")

        tab.js("window.scrollTo(0, 0)")
        colour = tab.js("getComputedStyle(document.body).backgroundColor")
        if not tab.tap("[data-theme-toggle]"):
            problem("the theme button cannot be tapped: it is off screen or covered")
        else:
            page, *bars = tab.js(THEME)
            if page == colour:
                problem("the theme button does not switch the theme")
            elif any(bar != page for bar in bars):
                problem(f"after a theme switch, the Safari bar is {bars}, but the page is {page}")

        links = tab.js(LINKS)
        look_at(links)
        for href in links["missing"]:
            problem(f"the link {href} does not show what it points to")

        # A link cut short: the page stays as it is, with no error.
        tab.js(f"location.hash = '{BROKEN_ADDRESS}'")
        tab.js(FRAMES)
        if first:
            tab.open(f"{base}?again#{BROKEN_ADDRESS}")
            now = tab.js(SNAPSHOT)
            home = [sid for sid in now["sections"] if now["views"][sid] == now["views"][now["sections"][0]]]
            if now["shown"] != home:
                problem(f"a broken address shows {now['shown']}, not the Today view {home}")
    finally:
        for text in tab.problems():
            problem(text)
        tab.close()
    return problems


def check_page() -> list[str]:
    """Open the page in a browser at each size in SIZES. Returns each problem once, and where it shows."""
    binary = find_browser()
    if not binary:
        return [no_browser()]
    found: dict[str, tuple[str, list[str]]] = {}
    stopped = []
    try:
        with serve() as base, Browser(binary) as browser:
            first = True
            for size in SIZES:
                for scheme in size[4]:
                    for key, text in check_case(browser, base, size, scheme, first).items():
                        found.setdefault(key, (text, []))[1].append(f"{size[0]} {size[1]} px {scheme}")
                    first = False
    except (BrowserProblem, OSError) as error:
        stopped = [f"the browser check could not finish: {error}"]
    return [f"{text} (on {', '.join(where)})" for text, where in found.values()] + stopped


# make look ------------------------------------------------------------------------------------


def look(address: str, out: str) -> int:
    """Save screenshots of one address, as a runner sees it, for a run to open and read."""
    binary = find_browser()
    if not binary:
        print(no_browser())
        return 1
    address = address.strip().lstrip("#")
    folder = Path(out) if out.strip() else Path(tempfile.gettempdir()) / "road-to-utrecht-look"
    folder.mkdir(parents=True, exist_ok=True)
    saved, problems = [], []
    try:
        with serve() as base, Browser(binary) as browser:
            for _, width, height, touch, scheme in SHOTS:
                tab = Tab(browser, width, height, touch, scheme)
                try:
                    tab.open(f"{base}#{address}" if address else base)
                    path = folder / f"{address or 'top'}-{width}-{scheme}.png"
                    tab.screenshot(path)
                    saved.append(path)
                finally:
                    problems += [f"{width} px, {scheme}: {text}" for text in tab.problems()]
                    tab.close()
    except (BrowserProblem, OSError) as error:
        problems.append(f"the browser could not finish: {error}")
    print(f"Screenshots of #{address or 'top'}. Open each one and read it as the runner would:")
    for path in saved:
        print(f"  {path}")
    if problems:
        print("The browser saw problems. Fix them first:")
        for text in dict.fromkeys(problems):
            print(f"  - {text}")
        return 1
    print("No errors in the browser console. make check tests the rest: tabs, links, sizes, sideways scroll.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "look":
        sys.exit(look(*(sys.argv[2:4] + ["", ""])[:2]))
    found = check_page()
    for text in found:
        print(f"  - {text}")
    print(f"{len(found)} problem(s) found." if found else "The page works in the browser.")
    sys.exit(1 if found else 0)
