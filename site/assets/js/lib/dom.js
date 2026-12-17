// Tiny helpers that build HTML and SVG elements safely, from plain text and attributes.
const SVG_NS = "http://www.w3.org/2000/svg";

function build(node, attrs, children) {
  for (const [name, value] of Object.entries(attrs || {})) {
    if (value === false || value === null || value === undefined) continue;
    if (name === "text") node.textContent = value;
    else node.setAttribute(name, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

export function h(tag, attrs, ...children) {
  return build(document.createElement(tag), attrs, children);
}

export function s(tag, attrs, ...children) {
  return build(document.createElementNS(SVG_NS, tag), attrs, children);
}

// Draw a chart at the real width of its box, and again when that width changes.
// A box in a hidden view has no width yet: then the chart takes the width of the page column.
// Use it for every chart and drawing: draw(width) builds the SVG at that width.
export function drawAtWidth(box, draw) {
  let last = 0;
  const render = (width) => {
    last = Math.round(width);
    draw(last);
  };
  let width = box.getBoundingClientRect().width;
  if (!width) {
    const column = box.closest("main") || document.body;
    const style = getComputedStyle(column);
    width = column.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
  }
  render(width);
  new ResizeObserver(([entry]) => {
    const w = entry.contentRect.width;
    if (w > 0 && Math.abs(w - last) > 8) render(w);
  }).observe(box);
}

// The small arrow at the end of a row that is a link.
export function chevron() {
  return h("span", { class: "chevron", "aria-hidden": "true" });
}

// One item of the "rows" part: a title, a muted note under it, and an optional end part.
// With href, the whole row is a link and ends with a chevron.
export function row({ title, note, href, end }) {
  const head = href
    ? h("a", { class: "row-title row-link", href }, title)
    : h("span", { class: "row-title" }, title);
  return h("li", { class: href ? "row has-link" : "row" },
    h("span", { class: "row-text" }, head, note ? h("span", { class: "row-note", text: note }) : null),
    end || null,
    href ? chevron() : null);
}
