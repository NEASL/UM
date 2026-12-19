"""Run every check on the repository. Used by `make check` and by the deploy workflow.

Each check adds a plain message to ERRORS when something is wrong.
The script exits with 1 if there is any error, so nothing broken is published.
"""

from __future__ import annotations

import re
import subprocess
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

from browser import check_page
from common import (
    DATA,
    DOCS,
    LOG_HEAD,
    PERSONAL,
    ROOT,
    RUNS,
    SECTIONS,
    SITE,
    WEEKS,
    git,
    log_entries,
    noisy_lines,
    parse_backlog,
    read_json,
)

ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


SKIP_DIRS = {".git", "__pycache__", ".ruff_cache", "node_modules", ".venv"}
TEXT_SUFFIXES = {
    ".md",
    ".html",
    ".css",
    ".js",
    ".json",
    ".py",
    ".yml",
    ".yaml",
    ".txt",
    ".svg",
    ".toml",
    ".csv",
}
LICENCE = SITE / "assets" / "fonts" / "OFL.txt"


def all_files() -> list[Path]:
    """Files in the repo: tracked files plus new files that .gitignore does not hide."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
        ).stdout
        names = sorted(set(filter(None, out.split("\0"))))
        return [ROOT / n for n in names if (ROOT / n).is_file()]
    except (OSError, subprocess.CalledProcessError):
        paths = (p for p in sorted(ROOT.rglob("*")) if p.is_file())
        return [p for p in paths if not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts)]


def text_files() -> list[Path]:
    names = {"Makefile", ".gitignore", ".editorconfig", "pre-push", "commit-msg"}
    return [
        p
        for p in all_files()
        if (p.suffix in TEXT_SUFFIXES or p.name in names) and p != LICENCE and p.name != ".gitkeep"
    ]


# 1. Structure -----------------------------------------------------------------------------

REQUIRED = [
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "Makefile",
    "ruff.toml",
    ".gitignore",
    ".editorconfig",
    "prompts/coach.md",
    "prompts/data.md",
    "prompts/maintain.md",
    "docs/STATUS.md",
    "docs/SESSION_LOG.md",
    "docs/BACKLOG.md",
    "docs/ISSUES.md",
    "docs/DECISIONS.md",
    "docs/DESIGN_SYSTEM.md",
    "docs/CONTENT_GUIDE.md",
    "docs/DATA_GUIDE.md",
    "docs/DATA_LOG.md",
    "docs/SOURCES.md",
    "site/index.html",
    "site/robots.txt",
    "site/favicon.svg",
    "site/assets/css/style.css",
    "site/assets/js/main.js",
    "site/assets/js/theme.js",
    "site/assets/js/lib/views.js",
    "site/data/race.json",
    "site/data/plan.json",
    "site/data/syllabus.json",
    "site/data/changelog.json",
    "personal/README.md",
    "personal/raw/.gitkeep",
    "scripts/common.py",
    "scripts/validate.py",
    "scripts/status.py",
    "scripts/next.py",
    "scripts/push.py",
    "scripts/start.py",
    "scripts/browser.py",
    ".githooks/pre-push",
    ".githooks/commit-msg",
    ".github/workflows/deploy.yml",
]
TOP_LEVEL = {
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "Makefile",
    "ruff.toml",
    ".gitignore",
    ".editorconfig",
    ".github",
    ".githooks",
    "docs",
    "prompts",
    "scripts",
    "site",
    "personal",
}
SITE_SUFFIXES = {".html", ".css", ".js", ".json", ".svg", ".woff2", ".txt"}
BANNED_SUFFIXES = {
    ".gpx",
    ".fit",
    ".tcx",
    ".kml",
    ".kmz",
    ".zip",
    ".gz",
    ".png",
    ".jpg",
    ".jpeg",
    ".heic",
    ".webp",
    ".gif",
    ".pdf",
    ".mp4",
    ".mov",
}
RAW_SUFFIXES = {".csv", ".json", ".txt", ".md"}


def check_structure() -> None:
    for name in REQUIRED:
        if not (ROOT / name).exists():
            fail(f"missing file: {name}")
    for top in sorted({p.relative_to(ROOT).parts[0] for p in all_files()}):
        if top not in TOP_LEVEL:
            fail(f"unexpected item at the top of the repo: {top}. Every file has one place (AGENTS.md)")
    allowed_docs = {Path(n).name for n in REQUIRED if n.startswith("docs/")}
    for doc in DOCS.iterdir():
        if doc.name not in allowed_docs:
            fail(f"new document docs/{doc.name}: do not add documents, use the existing ones")
    site_size = 0
    for path in all_files():
        name = rel(path)
        if path.suffix.lower() in BANNED_SUFFIXES:
            fail(f"{name}: this file type is not allowed in the repo (GPS, images, archives)")
        if path.stat().st_size > 2_000_000:
            fail(f"{name}: file is larger than 2 MB")
        if name.startswith("site/"):
            site_size += path.stat().st_size
            if path.suffix not in SITE_SUFFIXES:
                fail(f"{name}: file type not allowed in site/")
        if name.startswith("personal/raw/") and path.name != ".gitkeep" and path.suffix not in RAW_SUFFIXES:
            fail(f"{name}: personal/raw/ takes only .csv, .json, .txt or .md files")
    if site_size > 400_000:
        fail(f"site/ is {site_size // 1000} KB. Keep it under 400 KB so it loads fast on a phone")
    fonts = sorted(p.name for p in (SITE / "assets" / "fonts").iterdir())
    if len([f for f in fonts if f.endswith(".woff2")]) != 1 or "OFL.txt" not in fonts:
        fail("site/assets/fonts/ must hold exactly one .woff2 font and its licence OFL.txt")
    js_sections = SITE / "assets" / "js" / "sections"
    for script in js_sections.glob("*.js"):
        if script.stem not in SECTIONS:
            fail(f"{rel(script)}: section scripts must be named after a section id")


# 2. HTML --------------------------------------------------------------------------------------


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.refs: list[tuple[str, str, int]] = []
        self.sections: list[str] = []
        self.articles: list[str] = []
        self.meta: dict[str, str] = {}
        self.lang = ""
        self.button: dict | None = None
        self.problems: list[str] = []
        self.views: dict[str, str] = {}  # section id: the id of its view (data-view)
        self.tabs: list[str] = []  # the links in <nav class="tabs">, the one menu
        self.in_tabs = False
        self.preloads: list[str] = []  # fonts in <link rel="preload" as="font">

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        line = self.getpos()[0]
        if "id" in a:
            self.ids.append(a["id"])
        for key in ("href", "src"):
            if key in a:
                self.refs.append((key, a[key] or "", line))
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag == "section" and "id" in a:
            self.sections.append(a["id"])
            self.views[a["id"]] = a.get("data-view") or ""
        if tag == "nav" and "tabs" in (a.get("class") or "").split():
            self.in_tabs = True
        if tag == "a" and self.in_tabs:
            self.tabs.append(a.get("href") or "")
        if tag == "link" and a.get("rel") == "preload" and a.get("as") == "font":
            self.preloads.append(a.get("href") or "")
        if tag == "article" and "id" in a:
            self.articles.append(a["id"])
        if tag == "meta" and "name" in a:
            self.meta[a["name"]] = a.get("content", "")
        if tag == "img" and not a.get("alt"):
            self.problems.append(f"index.html:{line}: <img> needs alt text")
        if (
            tag == "svg"
            and a.get("aria-hidden") != "true"
            and not (a.get("role") == "img" and a.get("aria-label"))
        ):
            self.problems.append(
                f'index.html:{line}: <svg> needs aria-hidden="true" or role="img" with aria-label'
            )
        if tag == "button":
            self.button = {"line": line, "label": a.get("aria-label", ""), "text": ""}

    def handle_data(self, data):
        if self.button is not None:
            self.button["text"] += data.strip()

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_tabs = False
        if tag == "button" and self.button is not None:
            if not (self.button["label"] or self.button["text"]):
                self.problems.append(f"index.html:{self.button['line']}: <button> needs text or aria-label")
            self.button = None


def page() -> tuple[str, PageParser]:
    html = (SITE / "index.html").read_text(encoding="utf-8")
    parser = PageParser()
    parser.feed(html)
    return html, parser


def check_html() -> None:
    html, p = page()
    for problem in p.problems:
        fail(problem)
    if p.lang != "en":
        fail('index.html: <html lang="en"> is missing')
    if "noindex" not in p.meta.get("robots", ""):
        fail('index.html: <meta name="robots" content="noindex"> is missing')
    if "width=device-width" not in p.meta.get("viewport", ""):
        fail("index.html: viewport meta tag is missing")
    seen = set()
    for i in p.ids:
        if i in seen:
            fail(f"index.html: id '{i}' is used twice")
        seen.add(i)
    if p.sections != SECTIONS:
        fail(f"index.html: sections must be exactly {SECTIONS} in this order, found {p.sections}")
    last = -1
    for sid in SECTIONS:
        marks = [
            html.find(f"<!-- section: {sid} -->"),
            html.find(f'<section id="{sid}"'),
            html.find(f"<!-- /section: {sid} -->"),
        ]
        if -1 in marks or marks != sorted(marks) or marks[0] < last:
            fail(f"index.html: section '{sid}' needs its start comment, <section> and end comment, in order")
        last = marks[2]
    for key, value, line in p.refs:
        check_reference(f"index.html:{line}", key, value, SITE, set(p.ids))
    check_views(p)
    fonts = sorted(f.name for f in (SITE / "assets" / "fonts").glob("*.woff2"))
    if sorted(Path(href).name for href in p.preloads) != fonts:
        fail('index.html: preload the font file: <link rel="preload" as="font" href="assets/fonts/...">')
    robots = (SITE / "robots.txt").read_text(encoding="utf-8")
    if "Disallow: /" not in robots:
        fail("site/robots.txt must block search engines (Disallow: /)")


MAX_VIEWS = 5


def check_views(p: PageParser) -> None:
    """The page shows one view at a time (lib/views.js). docs/DESIGN_SYSTEM.md, "Navigation"."""
    order: list[str] = []
    for sid in p.sections:
        view = p.views.get(sid, "")
        if not view:
            fail(f'index.html: section {sid} needs data-view="<view id>" (docs/DESIGN_SYSTEM.md, Navigation)')
        elif view not in order:
            order.append(view)
    if len(order) > MAX_VIEWS:
        fail(f"index.html: {len(order)} views. Keep it to {MAX_VIEWS} or fewer")
    for view in order:
        first = next(sid for sid in p.sections if p.views.get(sid) == view)
        if view != first:
            fail(f"index.html: view '{view}' must take the id of its first section, '{first}'")
    wanted = sorted(f"#{view}" for view in order)
    if sorted(p.tabs) != wanted:
        fail(f'index.html: <nav class="tabs"> needs exactly one link per view, {wanted}. Found {p.tabs}')


def check_reference(where: str, key: str, value: str, base: Path, ids: set[str]) -> None:
    if value.startswith("#"):
        if value[1:] not in ids:
            fail(f"{where}: link to #{value[1:]}, but no element has that id")
    elif value.startswith("https://"):
        if key == "src":
            fail(f"{where}: loads {value} from outside the site. Keep every file in site/")
    elif value.startswith(("http://", "//")):
        fail(f"{where}: {value} is not a safe link. Use https:// for outside links only")
    elif value.startswith(("mailto:", "tel:")):
        fail(f"{where}: {value}: no contact links on a public site")
    elif value.startswith("/"):
        fail(f"{where}: {value}: paths must be relative, not start with /")
    else:
        target = (base / value.split("#")[0].split("?")[0]).resolve()
        if not target.exists():
            fail(f"{where}: {value} does not exist")
        if "personal" in target.parts:
            fail(f"{where}: the site must never link to personal/")


# 3. CSS and design tokens -----------------------------------------------------------------

TOKEN = re.compile(r"--([a-z0-9-]+):\s*light-dark\((#[0-9A-Fa-f]{6,8}),\s*(#[0-9A-Fa-f]{6,8})\);")
DOC_TOKEN = re.compile(r"^\| `--([a-z0-9-]+)` \| `(#[0-9A-Fa-f]{6,8})` \| `(#[0-9A-Fa-f]{6,8})` \|")
NAMED = re.compile(
    r":[^;{}]*\b(white|black|red|blue|green|gr[ae]y|orange|yellow|purple|pink|brown|navy|teal|silver)\b"
)
CONTRAST = [  # (foreground, background, minimum)
    ("text", "bg", 4.5),
    ("text", "surface", 4.5),
    ("text", "surface-2", 4.5),
    ("text", "warn-soft", 4.5),
    ("text", "accent-soft", 4.5),
    ("muted", "bg", 4.5),
    ("muted", "surface", 4.5),
    ("muted", "surface-2", 4.5),
    ("accent", "bg", 4.5),
    ("accent", "surface", 4.5),
    ("accent", "accent-soft", 4.5),
    ("on-accent", "accent", 4.5),
    ("warn", "warn-soft", 4.5),
    ("warn", "surface", 4.5),
    ("control", "bg", 3.0),
    ("control", "surface", 3.0),
]


def luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")[:6]
    channels = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def design_doc() -> tuple[dict, str]:
    tokens, font = {}, ""
    for line in (DOCS / "DESIGN_SYSTEM.md").read_text(encoding="utf-8").splitlines():
        m = DOC_TOKEN.match(line)
        if m:
            tokens[m.group(1)] = (m.group(2).upper(), m.group(3).upper())
        if line.startswith("Font name: "):
            font = line.removeprefix("Font name: ").strip("` ")
    return tokens, font


def check_css() -> None:
    css = (SITE / "assets" / "css" / "style.css").read_text(encoding="utf-8")
    block = re.search(r"/\* tokens:start \*/(.*?)/\* tokens:end \*/", css, re.S)
    if not block:
        fail("style.css: the token block (tokens:start ... tokens:end) is missing")
        return
    tokens = {m.group(1): (m.group(2).upper(), m.group(3).upper()) for m in TOKEN.finditer(block.group(1))}
    for line in block.group(1).splitlines():
        if line.strip().startswith("--") and not TOKEN.search(line):
            fail(f"style.css: token line has the wrong form: {line.strip()}")
    doc_tokens, font = design_doc()
    if tokens != doc_tokens:
        fail("style.css: colour tokens do not match the table in docs/DESIGN_SYSTEM.md")
    rest = css.replace(block.group(0), "")
    for line in rest.splitlines():
        code = line.split("/*")[0]
        if re.search(r"#[0-9A-Fa-f]{3,8}\b", code) or re.search(r"\b(rgb|rgba|hsl|hsla|oklch|lab)\(", code):
            fail(f"style.css: colour outside the token block: {line.strip()}. Use var(--token)")
        if NAMED.search(code):
            fail(f"style.css: named colour outside the token block: {line.strip()}")
    for family in re.findall(r"font-family:\s*([^;]+);", css):
        if family.strip() not in (f'"{font}"', "var(--font)"):
            fail(f"style.css: font-family {family.strip()} is not allowed. Use var(--font)")
    stack = re.search(r"--font:\s*([^;]+);", css)
    if not stack or not stack.group(1).strip().startswith(f'"{font}"'):
        fail(f'style.css: --font must start with "{font}" (docs/DESIGN_SYSTEM.md)')
    check_type_and_space(rest)
    for rule in hover_outside_media(css):
        fail(
            f"style.css: '{rule}' uses :hover outside @media (hover: hover). "
            "On a touch screen a tap would leave it on (docs/DESIGN_SYSTEM.md, iPhone and touch)"
        )
    for url in re.findall(r"url\(\"?([^\")]+)\"?\)", css):
        check_reference("style.css", "src", url, SITE / "assets" / "css", set())
    for theme, i in (("light", 0), ("dark", 1)):
        for fg, bg, minimum in CONTRAST:
            if fg in tokens and bg in tokens:
                ratio = contrast(tokens[fg][i], tokens[bg][i])
                if ratio < minimum:
                    fail(f"contrast {theme}: --{fg} on --{bg} is {ratio:.2f}, needs {minimum}")
            else:
                fail(f"style.css: token --{fg} or --{bg} is missing")
    allowed = {v for pair in tokens.values() for v in pair}
    for name in ("favicon.svg", "index.html"):
        for colour in re.findall(r"#[0-9A-Fa-f]{6}\b", (SITE / name).read_text(encoding="utf-8")):
            if colour.upper() not in allowed:
                fail(f"{name}: colour {colour} is not a design token")


HOVER_MEDIA = re.compile(r"@media[^{]*\(\s*hover\s*:\s*hover\s*\)")


def hover_outside_media(css: str) -> list[str]:
    """Rules with :hover that are not inside @media (hover: hover)."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    found, blocks, start = [], [], 0
    for brace in re.finditer(r"[{}]", css):
        if brace.group() == "{":
            prelude = " ".join(css[start : brace.start()].split())
            if ":hover" in prelude and not any(HOVER_MEDIA.match(block) for block in blocks):
                found.append(prelude)
            blocks.append(prelude)
        elif blocks:
            blocks.pop()
        start = brace.end()
    return found


MAX_SIZES = 6
MAX_WEIGHTS = 3
SPACE_PROPS = re.compile(r"(?<![a-z-])(margin|padding|gap|row-gap|column-gap)(-[a-z-]+)?\s*:\s*([^;}]+)")


def check_type_and_space(css: str) -> None:
    """One type scale (at most 6 sizes), at most 3 weights, and space in steps of 4 px."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"@font-face\s*{[^}]*}", "", css)
    doc = (DOCS / "DESIGN_SYSTEM.md").read_text(encoding="utf-8")
    sizes = {name: value.strip() for name, value in re.findall(r"--size-([a-z-]+):\s*([^;]+);", css)}
    if not sizes or len(sizes) > MAX_SIZES:
        fail(f"style.css: the type scale has {len(sizes)} --size-* tokens. Keep 1 to {MAX_SIZES}")
    doc_sizes = {
        name: value.replace("`", "").replace(" ", "")
        for name, value in re.findall(r"^\| `--size-([a-z-]+)` \| ([^|]+) \|", doc, re.M)
    }
    if doc_sizes != {name: value.replace(" ", "") for name, value in sizes.items()}:
        fail("style.css: the --size-* tokens do not match the type scale table in docs/DESIGN_SYSTEM.md")
    for value in re.findall(r"(?<![a-z-])font-size:\s*([^;}]+)", css):
        m = re.fullmatch(r"var\(--size-([a-z-]+)\)", value.strip())
        if not m or m.group(1) not in sizes:
            fail(f"style.css: font-size: {value.strip()}. Use a token of the type scale, var(--size-...)")
    weights = dict(re.findall(r"--weight-([a-z-]+):\s*(\d+);", css))
    if len(set(weights.values())) > MAX_WEIGHTS:
        fail(f"style.css: {len(set(weights.values()))} font weights. Keep it to {MAX_WEIGHTS}")
    for value in re.findall(r"(?<![a-z-])font-weight:\s*([^;}]+)", css):
        m = re.fullmatch(r"var\(--weight-([a-z-]+)\)", value.strip())
        if not m or m.group(1) not in weights:
            fail(f"style.css: font-weight: {value.strip()}. Use a weight token, var(--weight-...)")
    space = {int(n): int(v) for n, v in re.findall(r"--space-(\d+):\s*(\d+)px;", css)}
    doc_space = {int(n): int(v) for n, v in re.findall(r"`--space-(\d+)` \| (\d+) px", doc)}
    if not space or space != doc_space:
        fail("style.css: the --space-* tokens do not match the space table in docs/DESIGN_SYSTEM.md")
    for name, _, value in SPACE_PROPS.findall(css):
        for px in re.findall(r"(-?\d*\.?\d+)px", value):
            if float(px) % 4:
                fail(f"style.css: {name}: {value.strip()}. Space goes in steps of 4 px: use --space-*")
    for px in space.values():
        if px % 4:
            fail(f"style.css: a --space-* token is {px} px. Space goes in steps of 4 px")


# 4. JavaScript --------------------------------------------------------------------------------


def check_js() -> None:
    js_root = SITE / "assets" / "js"
    for script in sorted(js_root.rglob("*.js")):
        code = script.read_text(encoding="utf-8")
        name = rel(script)
        for target in re.findall(r"""import\s[^"']*["']([^"']+)["']""", code):
            if not target.startswith(("./", "../")):
                fail(f"{name}: import '{target}' must be a relative path inside the site")
            elif not (script.parent / target).resolve().exists():
                fail(f"{name}: import '{target}' does not exist")
        for call in re.findall(r"fetch\(\s*([`'\"][^`'\"]*)", code):
            if not call[1:].startswith("data/"):
                fail(f"{name}: fetch() may only load files from data/")
        if (
            script.parent.name == "sections"
            and re.search(r"\bs\(\s*[\"']svg[\"']", code)
            and "drawAtWidth" not in code
        ):
            fail(f"{name}: draws an SVG. Use drawAtWidth() from lib/dom.js, so it fits a hidden view too")
        if re.search(r"font-?(size|weight)", code, re.I):
            fail(f"{name}: set text sizes and weights in style.css with the type tokens, not in code")
        if "innerHTML" in code or "eval(" in code:
            fail(f"{name}: do not use innerHTML or eval. Use the helpers in lib/dom.js")
        if "localStorage" in code and script.name not in ("store.js", "theme.js"):
            fail(f"{name}: use lib/store.js to save things in the browser")
    main = (js_root / "main.js").read_text(encoding="utf-8")
    for script in (js_root / "sections").glob("*.js"):
        if f"./sections/{script.name}" not in main:
            fail(f"main.js does not load sections/{script.name}")


# 5. Data and numbers --------------------------------------------------------------------------


def hms(text: str) -> int:
    parts = [int(x) for x in text.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def pace(seconds: int, km: float = 42.195) -> str:
    per_km = round(seconds / km)
    return f"{per_km // 60}:{per_km % 60:02d}"


MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
# The runner's longest run so far is 11 km, so the first month with runs stays near it.
FIRST_LONG_RUN_KM = 12
# Each month has one clean, simple goal.
GOAL_WORDS = 14


def check_data() -> None:
    for path in (p for p in all_files() if p.suffix == ".json"):
        try:
            read_json(path)
        except ValueError as error:
            fail(f"{rel(path)}: not valid JSON ({error})")
            return
    _, parser = page()
    ids = set(parser.ids)

    race = read_json(DATA / "race.json")
    facts = {f.get("id"): f for f in race["facts"]}
    if len(facts) != len(race["facts"]):
        fail("race.json: fact ids must be unique")
    for f in race["facts"]:
        for key in ("id", "label", "value", "text", "status", "source", "checked"):
            if key not in f:
                fail(f"race.json: fact '{f.get('id')}' needs '{key}'")
        if f.get("status") not in ("confirmed", "not confirmed"):
            fail(f"race.json: fact '{f.get('id')}' status must be 'confirmed' or 'not confirmed'")
        if f.get("status") == "not confirmed" and not f.get("note"):
            fail(f"race.json: fact '{f.get('id')}' is not confirmed, so it needs a note")
        if not str(f.get("source", "")).startswith("https://"):
            fail(f"race.json: fact '{f.get('id')}' needs an https source")
        if not WEEKS.match(str(f.get("checked", ""))):
            fail(f"race.json: fact '{f.get('id')}' checked must look like '22 weeks to go'")
    race_day = date.fromisoformat(facts["date"]["value"])
    if facts["date"]["text"] != f"{race_day:%a} {race_day.day} {race_day:%b %Y}":
        fail("race.json: the date text does not match the date value")
    if race_day.weekday() != 6:
        fail("race.json: race day is expected on a Sunday")
    if facts["distance"]["value"] != 42.195:
        fail("race.json: the marathon distance is 42.195 km")
    if not re.fullmatch(r"\d\d:\d\d", facts["start"]["value"]):
        fail("race.json: start time must look like 10:30")
    cutoff_pace = pace(hms(facts["cutoff"]["value"]))
    if cutoff_pace not in facts["cutoff"].get("note", ""):
        fail(f"race.json: the cut-off note must give the pace {cutoff_pace} per km")

    plan = read_json(DATA / "plan.json")
    for goal in plan["goals"]:
        if pace(hms(goal["time"])) != goal["pace"]:
            fail(f"plan.json: {goal['label']} pace should be {pace(hms(goal['time']))}, not {goal['pace']}")
    months = plan["months"]
    names = [m["month"] for m in months]
    if names[-1] != MONTHS[race_day.month - 1]:
        fail("plan.json: the last month must be the race month")
    for a, b in zip(names, names[1:], strict=False):
        if MONTHS[(MONTHS.index(a) + 1) % 12] != b:
            fail(f"plan.json: months must follow each other ({a} then {b})")
    runs = [m["long_run_km"] for m in months[:-1]]
    # Months with no runs (0 km) may come first: the runner learns and gets ready.
    # The first month with runs starts low, then the long run grows step by step.
    running = [km for km in runs if km > 0]
    if runs[: len(runs) - len(running)] != [0] * (len(runs) - len(running)):
        fail("plan.json: a month with no runs (0 km) may only come before the first month with runs")
    if running and running[0] > FIRST_LONG_RUN_KM:
        fail(f"plan.json: the first month with runs reaches {running[0]} km. Keep it to {FIRST_LONG_RUN_KM}")
    for a, b in zip(running, running[1:], strict=False):
        if not 0 <= b - a <= 7:
            fail(f"plan.json: the long run grows from {a} to {b} km in one month. Keep it between 0 and 7 km")
    if months[-1]["long_run_km"] != round(facts["distance"]["value"], 1):
        fail("plan.json: the race month long run must be the race distance, 42.2")
    for m in months:
        if not (m.get("phase") and m.get("goal")):
            fail(f"plan.json: {m['month']} needs a phase and a goal")
            continue
        words = len(m["goal"].split())
        if words > GOAL_WORDS:
            fail(f"plan.json: the {m['month']} goal has {words} words. Keep it to {GOAL_WORDS}")
        for item in m.get("week", []):
            if set(item) != {"title", "text"}:
                fail(f"plan.json: each item of the {m['month']} week needs exactly a title and a text")

    syllabus = read_json(DATA / "syllabus.json")
    check_syllabus(syllabus, parser)
    check_lessons(syllabus)
    check_training()

    changelog = read_json(DATA / "changelog.json")
    for n, entry in enumerate(changelog, start=1):
        if entry.get("n") != n:
            fail(f"changelog.json: entry {n} must have n = {n} (add new entries at the end)")
        if not isinstance(entry.get("weeks_to_go"), int):
            fail(f"changelog.json: entry {n} needs weeks_to_go as a whole number")
        link = entry.get("link", "")
        if not link.startswith("#") or link[1:] not in ids | {lesson["id"] for lesson in syllabus["lessons"]}:
            fail(f"changelog.json: entry {n} link {link} must point to an id on the page")


KINDS = {"science", "mindset", "practice"}
LESSONS_PER_WEEK = 4


def check_syllabus(syllabus: dict, parser: PageParser) -> None:
    """The list of lessons: four a week, the three kinds mixed, in order."""
    kinds = {k["id"] for k in syllabus["kinds"]}
    if kinds != KINDS:
        fail(f"syllabus.json: the kinds must be exactly {sorted(KINDS)}")
    module_ids = [m["id"] for m in syllabus["modules"]]
    lessons = syllabus["lessons"]
    last_due, last_module = None, 0
    for n, lesson in enumerate(lessons, start=1):
        lid = lesson.get("id")
        if lid != f"lesson-{n:02d}":
            fail(f"syllabus.json: lesson {n} must have id lesson-{n:02d}, found {lid}")
        for key in ("module", "kind", "title", "learn", "due_weeks_to_go", "status"):
            if lesson.get(key) in (None, ""):
                fail(f"syllabus.json: {lid} needs '{key}'")
        if lesson.get("module") not in module_ids:
            fail(f"syllabus.json: {lid} has an unknown module")
        elif module_ids.index(lesson["module"]) < last_module:
            fail(f"syllabus.json: {lid} is in an earlier module than the lesson before it")
        else:
            last_module = module_ids.index(lesson["module"])
        if lesson.get("kind") not in kinds:
            fail(f"syllabus.json: {lid} kind must be one of {sorted(kinds)}")
        if lesson.get("status") not in ("planned", "live"):
            fail(f"syllabus.json: {lid} status must be planned or live")
        due = lesson.get("due_weeks_to_go")
        if not isinstance(due, int) or due < 0:
            fail(f"syllabus.json: {lid} due_weeks_to_go must be a whole number, 0 or more")
            continue
        if last_due is not None and due > last_due:
            fail(f"syllabus.json: {lid} is due earlier than the lesson before it")
        last_due = due
        if (lesson.get("status") == "live") != (lid in parser.articles):
            fail(f'syllabus.json: {lid} must be live if and only if index.html has <article id="{lid}">')
    for article in (a for a in parser.articles if a.startswith("lesson-")):
        if article not in {lesson.get("id") for lesson in lessons}:
            fail(f'index.html: <article id="{article}"> is not in syllabus.json')
    dues = [lesson["due_weeks_to_go"] for lesson in lessons if isinstance(lesson.get("due_weeks_to_go"), int)]
    if dues:
        for week in range(min(dues), max(dues) + 1):
            if dues.count(week) != LESSONS_PER_WEEK:
                fail(
                    f"syllabus.json: {dues.count(week)} lesson(s) at {week} weeks to go. "
                    f"Plan exactly {LESSONS_PER_WEEK} lessons each week"
                )
    order = [lesson.get("kind") for lesson in lessons]
    for i in range(2, len(order)):
        if order[i] == order[i - 1] == order[i - 2]:
            fail(f"syllabus.json: lessons {i - 1} to {i + 1} are all '{order[i]}'. Mix the kinds")
    for kind in kinds:
        if order.count(kind) < len(order) // 4:
            fail(f"syllabus.json: too few '{kind}' lessons. Each kind needs at least a quarter")


LESSON_PARTS = ["How it works", "Did you know?", "What it means for you", "Take it with you"]
LESSON_WORDS = (250, 900)


def check_lessons(syllabus: dict) -> None:
    """Every ready lesson follows the one lesson template in docs/CONTENT_GUIDE.md."""
    html = (SITE / "index.html").read_text(encoding="utf-8")
    kinds = {k["id"]: k["title"] for k in syllabus["kinds"]}
    for n, lesson in enumerate(syllabus["lessons"], start=1):
        if lesson.get("status") != "live":
            continue
        lid = lesson["id"]
        where = f"index.html: {lid}"
        found = re.search(rf'<article id="{lid}" class="lesson"[^>]*>(.*?)</article>', html, re.S)
        if not found:
            fail(f'{where}: write it as <article id="{lid}" class="lesson" ...> (docs/CONTENT_GUIDE.md)')
            continue
        body = found.group(1)
        eyebrow = f'<p class="eyebrow">Lesson {n} · {kinds.get(lesson["kind"], "?")}</p>'
        if eyebrow not in body:
            fail(f"{where}: the first line must be {eyebrow}")
        if f'<h3 id="{lid}-title">{lesson["title"]}</h3>' not in body:
            fail(f'{where}: the title must be <h3 id="{lid}-title"> with the title from syllabus.json')
        if 'class="in-short"' not in body:
            fail(f'{where}: the "In short" box is missing')
        parts = [re.sub(r"<[^>]+>", "", p).strip() for p in re.findall(r"<h4[^>]*>(.*?)</h4>", body, re.S)]
        if parts != LESSON_PARTS:
            fail(f"{where}: the parts must be {LESSON_PARTS}, in this order. Found {parts}")
        if '<aside class="did-you-know"' not in body:
            fail(f'{where}: "Did you know?" goes in <aside class="did-you-know">')
        if '<div class="take-away">' not in body:
            fail(f'{where}: "Take it with you" goes in <div class="take-away">')
        sources = re.search(r'<p class="lesson-sources">(.*?)</p>', body, re.S)
        if not sources or 'href="https://' not in sources.group(1):
            fail(f'{where}: needs <p class="lesson-sources"> with at least one https link')
        if 'href="#guide"' not in body:
            fail(f"{where}: needs the link back to all lessons (#guide)")
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        if not LESSON_WORDS[0] <= words <= LESSON_WORDS[1]:
            fail(f"{where}: has {words} words. Keep a lesson between {LESSON_WORDS[0]} and {LESSON_WORDS[1]}")


TRAINING_WEEK_KEYS = {"weeks_to_go", "runs", "km", "time_s", "long_run_km", "easy_pace", "avg_hr_easy", "gym"}


def check_training() -> None:
    """site/data/training.json, once a data run makes it: weekly totals only, nothing personal."""
    path = DATA / "training.json"
    if not path.exists():
        return
    training = read_json(path)
    if not isinstance(training, dict) or set(training) - {"updated_weeks_to_go", "weeks"}:
        fail("training.json: only 'updated_weeks_to_go' and 'weeks' are allowed at the top")
        return
    seen = []
    for week in training.get("weeks", []):
        extra = set(week) - TRAINING_WEEK_KEYS
        if extra:
            fail(f"training.json: field(s) {sorted(extra)} are not allowed. Weekly totals only")
        w = week.get("weeks_to_go")
        if not isinstance(w, int):
            fail("training.json: every week needs weeks_to_go as a whole number")
            continue
        seen.append(w)
        pace_text = week.get("easy_pace")
        if pace_text is not None and not re.fullmatch(r"\d{1,2}:\d\d", str(pace_text)):
            fail(f"training.json: easy_pace at {w} weeks to go must look like 6:15")
        for key in ("runs", "km", "time_s", "long_run_km", "avg_hr_easy", "gym"):
            value = week.get(key)
            if value is not None and (not isinstance(value, (int, float)) or value < 0):
                fail(f"training.json: {key} at {w} weeks to go must be a number, 0 or more")
    if seen != sorted(seen, reverse=True) or len(seen) != len(set(seen)):
        fail("training.json: list each week once, oldest first (weeks_to_go counts down)")


# 6. Backlog and session log ----------------------------------------------------------------


def check_backlog() -> None:
    tasks, problems = parse_backlog()
    for problem in problems:
        fail(problem)
    text = (DOCS / "BACKLOG.md").read_text(encoding="utf-8")
    headings = {
        "R": "## Requests from me",
        "C": "## Content",
        "A": "## Analysis",
        "M": "## Maintenance",
    }
    for heading in [*headings.values(), "## Questions for me", "## Ideas"]:
        if heading not in text.splitlines():
            fail(f"BACKLOG.md: section '{heading}' is missing")
    seen = set()
    for t in tasks:
        where = f"BACKLOG.md:{t.line_no}"
        if t.id in seen:
            fail(f"{where}: task id {t.id} is used twice")
        seen.add(t.id)
        if f"## {t.section}" != headings[t.lane]:
            fail(f"{where}: {t.id} belongs under '{headings[t.lane]}'")
        if t.done:
            if not WEEKS.match(t.fields.get("done", "")):
                fail(f"{where}: a done task ends with 'done: N weeks to go'")
            continue
        if t.due is None:
            fail(f"{where}: an open task needs 'due: N weeks to go'")
        if not t.fields.get("done when"):
            fail(f"{where}: an open task needs 'done when: ...'")
        if t.lane == "R" and t.fields.get("run") not in RUNS:
            fail(f"{where}: a request needs 'run: coach', 'run: data' or 'run: maintain'")
        if t.lane == "A" and not t.fields.get("data"):
            fail(f"{where}: an analysis task needs 'data: <file>'")


def check_log() -> None:
    entries = log_entries()
    if not entries:
        fail("SESSION_LOG.md: there is no log entry yet")
    for n, (heading, lines) in enumerate(entries, start=1):
        m = LOG_HEAD.match(f"## {heading}")
        if not m:
            fail(f"SESSION_LOG.md: heading '{heading}' must look like 'Run 001 · coach · 22 weeks to go'")
        elif int(m.group(1)) != n:
            fail(f"SESSION_LOG.md: run numbers must count up from 001 (found {m.group(1)} at place {n})")
        if not lines:
            fail(f"SESSION_LOG.md: '{heading}' has no lines")


# 7. Writing rules ---------------------------------------------------------------------------

DASHES = {"\u2014": "long dash", "\u2013": "middle dash", " " + "--" + " ": "double hyphen"}
BANNED_WORDS = [
    "obviously",
    "clearly",
    "simply",
    "basically",
    "utilize",
    "utilise",
    "leverage",
    "robust",
    "seamless",
    "seamlessly",
    "delve",
    "holistic",
    "synergy",
    "paradigm",
    "cutting-edge",
    "game-changer",
]
MAX_WORDS = 25


def site_sentences() -> list[tuple[str, str]]:
    """Sentences that a reader sees on the site, with where they come from."""
    html = (SITE / "index.html").read_text(encoding="utf-8")
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", "\n", html, flags=re.S)
    html = re.sub(r"<!--.*?-->", "\n", html, flags=re.S)
    chunks = [("index.html", t) for t in re.sub(r"<[^>]+>", "\n", html).split("\n")]
    for name in ("plan.json", "syllabus.json", "race.json", "changelog.json"):
        stack = [read_json(DATA / name)]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                stack.extend(item.values())
            elif isinstance(item, list):
                stack.extend(item)
            elif isinstance(item, str) and " " in item:
                chunks.append((name, item))
    sentences = []
    for where, chunk in chunks:
        for sentence in re.split(r"(?<=[.!?])\s+", chunk.strip()):
            if sentence:
                sentences.append((where, sentence))
    return sentences


def check_wording() -> None:
    for path in text_files():
        name = rel(path)
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for mark, label in DASHES.items():
                if mark in line:
                    fail(f"{name}:{n}: {label} found. Write two sentences, or use a comma or colon")
            if path.suffix in (".md", ".html", ".json") and path.parent != ROOT / "scripts":
                for word in BANNED_WORDS:
                    if re.search(rf"\b{re.escape(word)}\b", line, re.I):
                        fail(f"{name}:{n}: '{word}' is on the banned word list. Use plain words")
    for where, sentence in site_sentences():
        if len(sentence.split()) > MAX_WORDS:
            fail(f"{where}: sentence has more than {MAX_WORDS} words: '{sentence[:60]}...'")


# 8. No planned dates ------------------------------------------------------------------------

MONTH_NAMES = "|".join(MONTHS + [m[:3] for m in MONTHS])
DATE_PATTERNS = [
    re.compile(r"\b(19|20)\d\d-\d\d-\d\d\b"),
    re.compile(rf"\b\d{{1,2}} ({MONTH_NAMES})\.? (19|20)\d\d\b"),
    re.compile(rf"\b({MONTH_NAMES})\.? \d{{1,2}},? (19|20)\d\d\b"),
]
# DATA_LOG and STATUS name the export folders, which are real dates of the runner's data.
DATE_FREE_EXEMPT = {"docs/DATA_LOG.md", "docs/STATUS.md", "site/data/race.json"}


def check_dates() -> None:
    facts = {f["id"]: f for f in read_json(DATA / "race.json")["facts"]}
    race_day = date.fromisoformat(facts["date"]["value"])
    allowed = {race_day.isoformat(), f"{race_day.day} {race_day:%B %Y}", f"{race_day.day} {race_day:%b %Y}"}
    for path in text_files():
        name = rel(path)
        if name in DATE_FREE_EXEMPT or name.startswith("personal/"):
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            for pattern in DATE_PATTERNS:
                for m in pattern.finditer(line):
                    if m.group(0) not in allowed:
                        fail(f"{name}:{n}: date '{m.group(0)}'. Use 'N weeks to go', not a date")


# 9. Privacy --------------------------------------------------------------------------------

PRIVATE = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}"), "an email address"),
    (re.compile(r"(\+31|0031)[\s-]?\d|\b06[\s-]?\d{8}\b"), "a phone number"),
    (re.compile(r"-?\b\d{1,3}\.\d{5,}\s*[,;]\s*-?\d{1,3}\.\d{5,}\b"), "GPS coordinates"),
    (re.compile(r"\b[A-Z]{2}\d{2}[A-Z]{4}\d{8,}\b"), "a bank account number"),
]
POSTCODE = re.compile(r"\b[1-9]\d{3} ?[A-Z]{2}\b")
GPS_FIELDS = re.compile(r"\b(lat|lon|lng|latitude|longitude|position_lat|position_long)\b", re.I)
ACTIVITY_COLUMNS = [
    "date",
    "type",
    "distance_km",
    "duration_s",
    "avg_pace_s_per_km",
    "avg_hr",
    "max_hr",
    "elevation_gain_m",
    "rpe",
    "notes",
    "source",
]


def check_privacy() -> None:
    for path in text_files():
        name = rel(path)
        text = path.read_text(encoding="utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), start=1):
            for pattern, label in PRIVATE:
                if pattern.search(line):
                    fail(f"{name}:{n}: looks like {label}. Remove it: the repo is public")
            if (name.startswith(("personal/", "site/data/"))) and POSTCODE.search(line):
                fail(f"{name}:{n}: looks like a postcode. Remove it: the repo is public")
        if name.startswith("personal/") and path.suffix in (".csv", ".json") and GPS_FIELDS.search(text):
            fail(f"{name}: has GPS fields. Never commit GPS data (docs/DATA_GUIDE.md)")
        if name.startswith("site/") and "personal/" in text:
            fail(f"{name}: the site must never use files from personal/")
    table = PERSONAL / "activities.csv"
    if table.exists():
        header = table.read_text(encoding="utf-8").splitlines()[0].split(",")
        if header != ACTIVITY_COLUMNS:
            fail(f"personal/activities.csv: columns must be exactly {','.join(ACTIVITY_COLUMNS)}")


# 10. Rules and prompts ----------------------------------------------------------------------

HARD_RULES = 14  # AGENTS.md has at least this many hard rules. Add rules, never remove them.
PROMPT_MUSTS = ["AGENTS.md", "make start", "make push", "docs/CONTENT_GUIDE.md"]


def check_rules() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    block = re.search(r"^## 3\. Hard rules$(.*?)^## ", agents, re.S | re.M)
    rules = re.findall(r"^\d+\. \*\*", block.group(1), re.M) if block else []
    if len(rules) < HARD_RULES:
        fail(f"AGENTS.md: section 3 must keep at least {HARD_RULES} hard rules, found {len(rules)}")
    for prompt in sorted((ROOT / "prompts").glob("*.md")):
        text = prompt.read_text(encoding="utf-8")
        for must in PROMPT_MUSTS:
            if must not in text:
                fail(f"{rel(prompt)}: must mention {must}")
    hook = ROOT / ".githooks" / "pre-push"
    if hook.exists() and "make" not in hook.read_text(encoding="utf-8"):
        fail(".githooks/pre-push must run make check")
    hook = ROOT / ".githooks" / "commit-msg"
    if hook.exists() and "--clean-file" not in hook.read_text(encoding="utf-8"):
        fail(".githooks/commit-msg must clean the message with scripts/push.py --clean-file")
    # Commits that are not on origin/main yet: their messages must not talk about the session.
    if git("rev-parse", "--verify", "--quiet", "origin/main"):
        for commit in git("rev-list", "origin/main..HEAD").split():
            for line in noisy_lines(git("log", "-1", "--format=%B", commit)):
                fail(f"commit {commit[:7]}: remove '{line.strip()}' from its message (AGENTS.md, rule 14)")


# 11. The page in a real browser -------------------------------------------------------------


def check_browser() -> None:
    """Open the page in headless Chrome and use it as a runner would. scripts/browser.py says how."""
    for problem in check_page():
        fail(f"browser: {problem}")


CHECKS = [
    ("structure", check_structure),
    ("html and links", check_html),
    ("css and design", check_css),
    ("javascript", check_js),
    ("data and numbers", check_data),
    ("backlog", check_backlog),
    ("session log", check_log),
    ("writing rules", check_wording),
    ("no planned dates", check_dates),
    ("privacy", check_privacy),
    ("rules and prompts", check_rules),
    ("page in a browser", check_browser),
]


def main() -> int:
    for label, check in CHECKS:
        before = len(ERRORS)
        try:
            check()
        except (OSError, KeyError, ValueError, IndexError, TypeError) as error:
            fail(f"{label}: the check itself failed ({type(error).__name__}: {error})")
        status = "ok" if len(ERRORS) == before else f"{len(ERRORS) - before} problem(s)"
        print(f"  {label:<18} {status}")
    if ERRORS:
        print(f"\n{len(ERRORS)} problem(s) found:")
        for error in ERRORS:
            print(f"  - {error}")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
