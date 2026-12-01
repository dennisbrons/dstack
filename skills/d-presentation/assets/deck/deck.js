// The deck engine. Slide content lives in content.js (SCENES) and index.html.

// Excalidraw colors: a pastel fill under a dark hand-drawn stroke.
const COLORS = {
  blue: "#a5d8ff",
  green: "#b2f2bb",
  violet: "#d0bfff",
  yellow: "#ffec99",
  red: "#ffc9c9",
  gray: "#e9ecef",
};
// Strokes and text colors dark enough to read on the off-white paper.
const STROKES = {
  ink: "#1e1e1e",
  blue: "#1971c2",
  green: "#237032",
  red: "#c92a2a",
  gray: "#868e96",
  orange: "#e8590c",
};
const INK = STROKES.ink;
const NOTE_RED = "#e03131";
const LABEL_GRAY = "#495057";
const SVG_NS = "http://www.w3.org/2000/svg";
// Every drawing uses this viewBox. clawd.js maps tour points with it too.
const SCENE_WIDTH = 1200;
const SCENE_HEIGHT = 560;

// A fixed seed draws the same wobble every time the slide is shown.
function roughOptions(fill, seed) {
  return {
    seed: seed,
    roughness: 1.2,
    bowing: 1,
    stroke: INK,
    strokeWidth: 1.6,
    fill: fill,
    fillStyle: "hachure",
    hachureGap: 7,
    fillWeight: 1.1,
  };
}

function addText(parent, x, y, text, options) {
  const node = document.createElementNS(SVG_NS, "text");
  node.setAttribute("x", String(x));
  node.setAttribute("y", String(y));
  node.setAttribute("text-anchor", options.anchor ?? "middle");
  node.setAttribute("font-size", String(options.size ?? 20));
  const style = [];
  if (options.color !== undefined) {
    style.push(`fill: ${options.color}`);
  }
  if (options.mono === true) {
    style.push('font-family: "SF Mono", ui-monospace, Menlo, Consolas, monospace');
  }
  if (style.length > 0) {
    node.setAttribute("style", style.join("; "));
  }
  node.textContent = text;
  parent.appendChild(node);
  return node;
}

// A title and small lines, centred on a point: used by boxes, circles and diamonds.
function addTitleBlock(parent, centreX, centreY, title, lines) {
  const lineHeight = 24;
  const blockHeight = 28 + lines.length * lineHeight;
  let y = centreY - blockHeight / 2 + 24;
  const texts = [addText(parent, centreX, y, title, { size: 24 })];
  for (const line of lines) {
    y += lineHeight;
    texts.push(addText(parent, centreX, y, line, { size: 17 }));
  }
  return texts;
}

function drawBox(parent, rc, shape, seed) {
  parent.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, roughOptions(COLORS[shape.fill], seed)));
  const lines = shape.lines ?? [];
  if (shape.textTop === true) {
    const texts = [addText(parent, shape.x + shape.w / 2, shape.y + 34, shape.title, { size: 24 })];
    lines.forEach((line, i) => texts.push(addText(parent, shape.x + shape.w / 2, shape.y + 58 + i * 24, line, { size: 17 })));
    return texts;
  }
  return addTitleBlock(parent, shape.x + shape.w / 2, shape.y + shape.h / 2, shape.title, lines);
}

function drawCircle(parent, rc, shape, seed) {
  parent.appendChild(rc.circle(shape.x, shape.y, shape.r * 2, roughOptions(COLORS[shape.fill], seed)));
  if (shape.title === undefined) {
    return [];
  }
  return addTitleBlock(parent, shape.x, shape.y, shape.title, shape.lines ?? []);
}

function drawDiamond(parent, rc, shape, seed) {
  const { x, y, w, h } = shape;
  const points = [[x + w / 2, y], [x + w, y + h / 2], [x + w / 2, y + h], [x, y + h / 2]];
  parent.appendChild(rc.polygon(points, roughOptions(COLORS[shape.fill], seed)));
  return addTitleBlock(parent, x + w / 2, y + h / 2, shape.title, shape.lines ?? []);
}

function drawPoly(parent, rc, shape, seed) {
  parent.appendChild(rc.polygon(shape.points, roughOptions(COLORS[shape.fill], seed)));
  return [];
}

function drawLine(parent, rc, shape, seed) {
  const options = { seed: seed, roughness: 1, bowing: 0.8, stroke: STROKES[shape.stroke ?? "ink"], strokeWidth: shape.width ?? 1.8 };
  if (shape.dash === true) {
    options.strokeLineDash = [10, 8];
  }
  const path = shape.curve === true ? rc.curve(shape.points, options) : rc.linearPath(shape.points, options);
  parent.appendChild(path);
  return [];
}

function drawFrame(parent, rc, shape, seed) {
  const options = roughOptions(undefined, seed);
  options.strokeLineDash = [10, 8];
  options.strokeWidth = 1.3;
  parent.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, options));
  return [addText(parent, shape.x + shape.w / 2, shape.y + 34, shape.title, { size: 22 })];
}

function drawChip(parent, rc, shape, seed) {
  parent.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, roughOptions(COLORS[shape.fill], seed)));
  return [addText(parent, shape.x + shape.w / 2, shape.y + shape.h / 2 + 7, shape.text, { size: 19 })];
}

// A deleted part: a grey box struck through with two red lines.
function drawGone(parent, rc, shape, seed) {
  parent.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, roughOptions(COLORS.gray, seed)));
  const texts = [addText(parent, shape.x + shape.w / 2, shape.y + shape.h / 2 + 6, shape.text, { size: 18, color: LABEL_GRAY })];
  const strike = { seed: seed + 1, roughness: 1.4, stroke: NOTE_RED, strokeWidth: 2.4 };
  parent.appendChild(rc.line(shape.x - 6, shape.y + 6, shape.x + shape.w + 6, shape.y + shape.h - 6, strike));
  parent.appendChild(rc.line(shape.x - 6, shape.y + shape.h - 6, shape.x + shape.w + 6, shape.y + 6, strike));
  return texts;
}

// Lines of code on a light card. A line's tone colors it: "add" green, "del" red.
function drawCode(parent, rc, shape, seed) {
  const options = roughOptions("#f8f9fa", seed);
  options.fillStyle = "solid";
  parent.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, options));
  const size = shape.size ?? 22;
  const top = shape.y + (shape.h - shape.lines.length * size * 1.6) / 2 + size * 1.15;
  return shape.lines.map((line, i) => addText(parent, shape.x + 24, top + i * size * 1.6, line.text, {
    size,
    anchor: "start",
    mono: true,
    color: line.tone === "add" ? STROKES.green : line.tone === "del" ? STROKES.red : INK,
  }));
}

// A grid of dots, filled group by group: a count you can see at a glance.
function dotLayout(shape) {
  const total = shape.groups.reduce((sum, group) => sum + group.count, 0);
  const gap = shape.gap ?? shape.r * 2.8;
  const rows = Math.ceil(total / shape.cols);
  return { total, gap, w: (Math.min(total, shape.cols) - 1) * gap + shape.r * 2, h: (rows - 1) * gap + shape.r * 2 };
}

function drawDots(parent, rc, shape, seed) {
  const { gap } = dotLayout(shape);
  let i = 0;
  for (const group of shape.groups) {
    for (let n = 0; n < group.count; n++) {
      const cx = shape.x + shape.r + (i % shape.cols) * gap;
      const cy = shape.y + shape.r + Math.floor(i / shape.cols) * gap;
      const options = roughOptions(COLORS[group.fill], seed + i);
      options.fillStyle = "solid";
      parent.appendChild(rc.circle(cx, cy, shape.r * 2, options));
      i++;
    }
  }
  return [];
}

// A stick figure standing with its feet on (x, y).
function drawPerson(parent, rc, shape, seed) {
  const h = shape.h ?? 90;
  const { x, y } = shape;
  const head = h * 0.15;
  const options = { seed: seed, roughness: 1, stroke: INK, strokeWidth: 2 };
  const headOptions = roughOptions(COLORS[shape.fill ?? "yellow"], seed);
  headOptions.fillStyle = "solid";
  parent.appendChild(rc.circle(x, y - h + head, head * 2, headOptions));
  parent.appendChild(rc.line(x, y - h + head * 2, x, y - h * 0.38, options));
  parent.appendChild(rc.line(x - h * 0.26, y - h * 0.62, x + h * 0.26, y - h * 0.62, options));
  parent.appendChild(rc.line(x, y - h * 0.38, x - h * 0.2, y, options));
  parent.appendChild(rc.line(x, y - h * 0.38, x + h * 0.2, y, options));
  if (shape.label === undefined) {
    return [];
  }
  return [addText(parent, x, y + 26, shape.label, { size: 19 })];
}

// An orange ring drawn around something to point at it. It draws itself when its step appears.
function drawRing(parent, rc, shape, seed) {
  const options = { seed: seed, roughness: 1.6, bowing: 1.5, stroke: STROKES[shape.color ?? "orange"], strokeWidth: 3.2 };
  const ring = rc.ellipse(shape.x + shape.w / 2, shape.y + shape.h / 2, shape.w, shape.h, options);
  parent.appendChild(ring);
  parent.classList.add("ring");
  return [];
}

// The arrow bends through a point pushed sideways from the middle of the line.
function drawArrow(parent, rc, shape, seed) {
  const [x1, y1] = shape.from;
  const [x2, y2] = shape.to;
  const bend = shape.bend ?? 0;
  const dx = x2 - x1;
  const dy = y2 - y1;
  const length = Math.hypot(dx, dy);
  const midX = (x1 + x2) / 2 - (dy / length) * bend;
  const midY = (y1 + y2) / 2 + (dx / length) * bend;
  const options = { seed: seed, roughness: 1, bowing: 0.6, stroke: STROKES[shape.stroke ?? "ink"], strokeWidth: 1.8 };
  if (shape.dash === true) {
    options.strokeLineDash = [8, 7];
  }
  parent.appendChild(rc.curve([[x1, y1], [midX, midY], [x2, y2]], options));

  const angle = Math.atan2(y2 - midY, x2 - midX);
  const headLength = 16;
  delete options.strokeLineDash;
  for (const side of [-1, 1]) {
    const headAngle = angle + Math.PI + side * 0.45;
    const hx = x2 + Math.cos(headAngle) * headLength;
    const hy = y2 + Math.sin(headAngle) * headLength;
    parent.appendChild(rc.line(x2, y2, hx, hy, options));
  }

  if (shape.label === undefined) {
    return [];
  }
  return [addText(parent, shape.labelAt[0], shape.labelAt[1], shape.label, { size: 17, color: LABEL_GRAY })];
}

const DRAWERS = {
  box: drawBox,
  circle: drawCircle,
  diamond: drawDiamond,
  poly: drawPoly,
  line: drawLine,
  frame: drawFrame,
  chip: drawChip,
  gone: drawGone,
  code: drawCode,
  dots: drawDots,
  person: drawPerson,
  ring: drawRing,
  arrow: drawArrow,
  label: (parent, rc, shape) => [addText(parent, shape.x, shape.y, shape.text, { size: shape.size, color: LABEL_GRAY, anchor: shape.anchor })],
  text: (parent, rc, shape) => [addText(parent, shape.x, shape.y, shape.text, { size: shape.size ?? 24, anchor: shape.anchor })],
  note: (parent, rc, shape) => [addText(parent, shape.x, shape.y, shape.text, { size: 21, color: NOTE_RED, anchor: shape.anchor })],
};

// The text nodes each shape drew, kept for the layout check.
const drawnShapes = new WeakMap();

// Each shape is a group, so a step can show or hide it as one piece and a rotation turns it whole.
function drawScene(svg, shapes) {
  if (svg.childNodes.length > 0) {
    return;
  }
  const rc = rough.svg(svg);
  const drawn = [];
  let seed = 1;
  for (const shape of shapes) {
    const group = document.createElementNS(SVG_NS, "g");
    group.setAttribute("data-step", String(shape.step ?? 0));
    svg.appendChild(group);
    const texts = DRAWERS[shape.kind](group, rc, shape, seed);
    if (shape.rotate !== undefined) {
      const { left, top, right, bottom } = bounds(shape);
      group.setAttribute("transform", `rotate(${shape.rotate} ${(left + right) / 2} ${(top + bottom) / 2})`);
    }
    drawn.push({ shape, texts });
    seed += 3;
  }
  for (const ring of svg.querySelectorAll(".ring path")) {
    const length = ring.getTotalLength();
    ring.style.strokeDasharray = String(length);
    ring.style.setProperty("--ring-length", String(length));
  }
  drawnShapes.set(svg, drawn);
}

// Each card gets a hand-drawn border sized to the card, in the colors of its data-tone from style.css.
function drawCardFrames(slide) {
  const cards = slide.querySelectorAll(".card");
  let seed = 40;
  for (const card of cards) {
    const frame = card.querySelector(".card-frame");
    frame.replaceChildren();
    const box = frame.getBoundingClientRect();
    const style = getComputedStyle(card);
    const rc = rough.svg(frame);
    const options = roughOptions(style.getPropertyValue("--tone-fill").trim(), seed);
    options.fillStyle = "solid";
    options.stroke = style.getPropertyValue("--tone-ink").trim();
    frame.appendChild(rc.rectangle(4, 4, box.width - 8, box.height - 8, options));
    seed += 5;
  }
}

// Steps: a shape with `step: n`, or an element with data-step="n", appears on the n-th click.
// Step 0 is what the slide shows when it opens.
function stepParts(slide) {
  return [...slide.querySelectorAll("[data-step]")];
}

function lastStep(slide) {
  return stepParts(slide).reduce((max, part) => Math.max(max, Number(part.dataset.step)), 0);
}

function setStep(slide, step) {
  slide.dataset.at = String(step);
  for (const part of stepParts(slide)) {
    const hidden = Number(part.dataset.step) > step;
    part.classList.toggle("pending", hidden);
  }
}

const params = new URLSearchParams(location.search);
// ?end opens every slide with all its steps shown, for screenshots. ?at does the same for older scripts.
const showAllSteps = params.has("end") || params.has("at") || params.has("check");

const slides = document.querySelectorAll(".slide");
const dots = document.getElementById("dots");
let current = 0;

for (let i = 0; i < slides.length; i++) {
  const dot = document.createElement("button");
  dot.setAttribute("aria-label", `Slide ${i + 1}`);
  dot.addEventListener("click", (event) => {
    event.stopPropagation();
    show(i);
  });
  dots.appendChild(dot);
}

function show(index, atEnd = false) {
  const last = slides.length - 1;
  current = Math.max(0, Math.min(index, last));
  for (let i = 0; i < slides.length; i++) {
    slides[i].classList.toggle("active", i === current);
    dots.children[i].classList.toggle("active", i === current);
  }
  const slide = slides[current];
  const scene = SCENES[slide.dataset.scene];
  if (scene !== undefined) {
    drawScene(slide.querySelector(".scene"), scene);
  }
  drawCardFrames(slide);
  setStep(slide, atEnd || showAllSteps ? lastStep(slide) : 0);
  history.replaceState(null, "", `${location.search}#${current + 1}`);
}

function forward() {
  const slide = slides[current];
  const at = Number(slide.dataset.at);
  if (at < lastStep(slide)) {
    setStep(slide, at + 1);
  } else {
    show(current + 1);
  }
}

function backward() {
  const slide = slides[current];
  const at = Number(slide.dataset.at);
  if (at > 0) {
    setStep(slide, at - 1);
  } else if (current > 0) {
    show(current - 1, true);
  }
}

document.addEventListener("keydown", (event) => {
  if (event.key === "ArrowRight" || event.key === " " || event.key === "PageDown") {
    forward();
  }
  if (event.key === "ArrowLeft" || event.key === "PageUp") {
    backward();
  }
});

// Clicking the left third goes back, anywhere else goes forward. A click on a link opens the link.
document.getElementById("deck").addEventListener("click", (event) => {
  if (event.target.closest("a, [data-clawd]") !== null) {
    return;
  }
  if (event.clientX < window.innerWidth / 3) {
    backward();
  } else {
    forward();
  }
});

window.addEventListener("resize", () => {
  drawCardFrames(slides[current]);
});

// ?still turns off the fades, for screenshots.
if (params.has("still")) {
  document.body.classList.add("still");
}

// The font must load before the first drawing, or the labels measure in the fallback font.
document.fonts.load('20px "Virgil"').then(() => {
  if (params.has("check")) {
    checkDeck();
    return;
  }
  const fromHash = Number(location.hash.slice(1)) - 1;
  show(Number.isInteger(fromHash) ? fromHash : 0);
});

// ?check lays out every slide, measures it, and writes the problems as JSON into
// <pre id="deck-check">, so a headless browser's --dump-dom can read them.
// It finds what a screenshot hides at a glance: text a few units wider than its shape,
// a shape just outside the drawing, a title that wraps, a missing scene or tour, a gap in the steps.
const TEXT_PADDING = 6;
const OVERFLOW_TOLERANCE = 2;

function shapeName(shape) {
  return shape.title ?? shape.text ?? shape.label ?? shape.kind;
}

// The area a shape covers, and the width its text may use.
function bounds(shape) {
  if (shape.kind === "arrow") {
    const [x1, y1] = shape.from;
    const [x2, y2] = shape.to;
    return { left: Math.min(x1, x2), top: Math.min(y1, y2), right: Math.max(x1, x2), bottom: Math.max(y1, y2) };
  }
  if (shape.kind === "poly" || shape.kind === "line") {
    const xs = shape.points.map((point) => point[0]);
    const ys = shape.points.map((point) => point[1]);
    return { left: Math.min(...xs), top: Math.min(...ys), right: Math.max(...xs), bottom: Math.max(...ys) };
  }
  if (shape.kind === "circle") {
    return { left: shape.x - shape.r, top: shape.y - shape.r, right: shape.x + shape.r, bottom: shape.y + shape.r, textWidth: shape.r * 1.7 };
  }
  if (shape.kind === "dots") {
    const { w, h } = dotLayout(shape);
    return { left: shape.x, top: shape.y, right: shape.x + w, bottom: shape.y + h };
  }
  if (shape.kind === "person") {
    const h = shape.h ?? 90;
    return { left: shape.x - h * 0.3, top: shape.y - h, right: shape.x + h * 0.3, bottom: shape.y };
  }
  if (shape.w === undefined) {
    return null;
  }
  const box = { left: shape.x, top: shape.y, right: shape.x + shape.w, bottom: shape.y + shape.h, textWidth: shape.w };
  if (shape.kind === "diamond") {
    box.textWidth = shape.w * 0.6;
  }
  if (shape.kind === "ring") {
    box.textWidth = undefined;
  }
  return box;
}

function insideDrawing(left, top, right, bottom) {
  return left >= 0 && top >= 0 && right <= SCENE_WIDTH && bottom <= SCENE_HEIGHT;
}

function checkShape(shape, texts) {
  const problems = [];
  const name = shapeName(shape);
  const area = bounds(shape);
  if (area !== null && !insideDrawing(area.left, area.top, area.right, area.bottom)) {
    problems.push(shape.kind === "arrow"
      ? `an arrow leaves the ${SCENE_WIDTH} by ${SCENE_HEIGHT} drawing`
      : `the ${shape.kind} "${name}" leaves the ${SCENE_WIDTH} by ${SCENE_HEIGHT} drawing`);
  }
  for (const text of texts) {
    const box = text.getBBox();
    if (!insideDrawing(box.x, box.y, box.x + box.width, box.y + box.height)) {
      problems.push(`the text "${text.textContent}" leaves the drawing`);
    }
    if (area === null || area.textWidth === undefined || shape.kind === "person") {
      continue;
    }
    if (text.getComputedTextLength() > area.textWidth - 2 * TEXT_PADDING) {
      problems.push(`the text "${text.textContent}" is wider than its ${shape.kind}`);
    }
    if (box.y < area.top - OVERFLOW_TOLERANCE || box.y + box.height > area.bottom + OVERFLOW_TOLERANCE) {
      problems.push(`the text "${text.textContent}" sticks out of the top or bottom of its ${shape.kind}`);
    }
  }
  return problems;
}

function checkSteps(slide) {
  const used = new Set(stepParts(slide).map((part) => Number(part.dataset.step)));
  const problems = [];
  for (let step = 1; step <= lastStep(slide); step++) {
    if (!used.has(step)) {
      problems.push(`nothing appears on step ${step}, so that click does nothing`);
    }
  }
  return problems;
}

function checkSlide(slide) {
  const problems = [];
  for (const heading of slide.querySelectorAll("h1")) {
    const lineHeight = parseFloat(getComputedStyle(heading).lineHeight);
    if (heading.getBoundingClientRect().height > lineHeight * 1.5) {
      problems.push(`the title "${heading.textContent.trim()}" wraps to more than one line`);
    }
  }
  if (slide.querySelectorAll(".lede").length > 1) {
    problems.push("the slide has more than one lede");
  }
  const clawd = slide.querySelector("[data-clawd]");
  if (clawd !== null && (typeof TOURS === "undefined" || TOURS[clawd.dataset.tour] === undefined)) {
    problems.push(`TOURS has no tour named "${clawd.dataset.tour}"`);
  }
  const svg = slide.querySelector(".scene");
  if (svg !== null && SCENES[slide.dataset.scene] === undefined) {
    problems.push(`SCENES has no scene named "${slide.dataset.scene}"`);
  }
  for (const { shape, texts } of (svg === null ? undefined : drawnShapes.get(svg)) ?? []) {
    problems.push(...checkShape(shape, texts));
  }
  problems.push(...checkSteps(slide));
  problems.push(...checkBlocks(slide));
  problems.push(...checkColors(slide));
  return problems;
}

// WCAG contrast: 4.5 for body text, 3 for large text.
const LARGE_TEXT_PX = 24;
const MIN_CONTRAST = 4.5;
const MIN_CONTRAST_LARGE = 3;
// Text more saturated than this is a color, not black or gray.
const COLORED_SATURATION = 0.25;
const TEXT_PARTS = "h1, h2, p, .stats b, .stats span, .byline, .eyebrow";

function parseColor(css) {
  const probe = document.createElement("span");
  probe.style.color = css;
  document.body.appendChild(probe);
  const [r, g, b] = getComputedStyle(probe).color.match(/[\d.]+/g).map(Number);
  probe.remove();
  return [r, g, b];
}

function luminance([r, g, b]) {
  const linear = (c) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b);
}

function contrast(a, b) {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}

function saturation([r, g, b]) {
  const max = Math.max(r, g, b);
  return max === 0 ? 0 : (max - Math.min(r, g, b)) / max;
}

function sameColor(a, b) {
  return a.every((channel, i) => Math.abs(channel - b[i]) <= 2);
}

function checkColors(slide) {
  const problems = [];
  const paper = parseColor(getComputedStyle(document.body).backgroundColor);
  for (const part of slide.querySelectorAll(TEXT_PARTS)) {
    const text = part.textContent.trim();
    if (text === "" || part.closest("[data-clawd]") !== null) {
      continue;
    }
    const style = getComputedStyle(part);
    const color = parseColor(style.color);
    const card = part.closest(".card");
    const cardStyle = card === null ? null : getComputedStyle(card);
    const fill = cardStyle === null ? "" : cardStyle.getPropertyValue("--tone-fill").trim();
    const background = fill === "" ? paper : parseColor(fill);
    const quoted = text.length > 40 ? `${text.slice(0, 40)}...` : text;
    const large = parseFloat(style.fontSize) >= LARGE_TEXT_PX;
    const needed = large ? MIN_CONTRAST_LARGE : MIN_CONTRAST;
    const ratio = contrast(color, background);
    if (ratio < needed) {
      problems.push(`the text "${quoted}" has contrast ${ratio.toFixed(1)} on its background, below ${needed}`);
    }
    const inkCss = cardStyle === null ? "" : cardStyle.getPropertyValue("--tone-ink").trim();
    const ink = inkCss === "" ? null : parseColor(inkCss);
    if (ink !== null && saturation(color) > COLORED_SATURATION && !sameColor(color, ink)) {
      problems.push(`the text "${quoted}" is colored, but not in the ${card.dataset.tone ?? "green"} tone of its card`);
    }
  }
  return problems;
}

// Cards grow past their grid when their text is long, so each block is measured on its own,
// not only the slide's direct children.
const BLOCKS = ".eyebrow, h1, .lede, .byline, .scene, .stats, .card, .sources";

function blockName(block) {
  const heading = block.querySelector("h2");
  const label = heading === null ? "" : ` "${heading.textContent.trim()}"`;
  return `${block.tagName.toLowerCase()}.${block.getAttribute("class").split(" ")[0]}${label}`;
}

function overlaps(a, b) {
  return a.left < b.right - OVERFLOW_TOLERANCE && b.left < a.right - OVERFLOW_TOLERANCE
    && a.top < b.bottom - OVERFLOW_TOLERANCE && b.top < a.bottom - OVERFLOW_TOLERANCE;
}

function checkBlocks(slide) {
  const problems = [];
  const slideBox = slide.getBoundingClientRect();
  const blocks = [...slide.querySelectorAll(BLOCKS)].map((block) => ({ block, box: block.getBoundingClientRect() }));
  for (const { block, box } of blocks) {
    if (box.bottom > slideBox.bottom + OVERFLOW_TOLERANCE || box.right > slideBox.right + OVERFLOW_TOLERANCE) {
      problems.push(`the ${blockName(block)} runs off the slide`);
    }
  }
  for (let i = 0; i < blocks.length; i++) {
    for (let j = i + 1; j < blocks.length; j++) {
      if (overlaps(blocks[i].box, blocks[j].box)) {
        problems.push(`the ${blockName(blocks[i].block)} overlaps the ${blockName(blocks[j].block)}`);
      }
    }
  }
  return problems;
}

function checkDeck() {
  const problems = [];
  for (let i = 0; i < slides.length; i++) {
    show(i);
    for (const problem of checkSlide(slides[i])) {
      problems.push(`slide ${i + 1}: ${problem}`);
    }
  }
  const report = document.createElement("pre");
  report.id = "deck-check";
  report.hidden = true;
  report.textContent = JSON.stringify({ slides: slides.length, problems });
  document.body.appendChild(report);
}
