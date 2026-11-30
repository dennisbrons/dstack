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
const INK = "#1e1e1e";
const NOTE_RED = "#e03131";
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

function addText(svg, x, y, text, options) {
  const node = document.createElementNS(SVG_NS, "text");
  node.setAttribute("x", String(x));
  node.setAttribute("y", String(y));
  node.setAttribute("text-anchor", options.anchor ?? "middle");
  node.setAttribute("font-size", String(options.size ?? 20));
  if (options.color !== undefined) {
    node.setAttribute("style", `fill: ${options.color}`);
  }
  node.textContent = text;
  svg.appendChild(node);
  return node;
}

// The title sits above the box's centre and each extra line below it.
function drawBox(svg, rc, shape, seed) {
  const fill = COLORS[shape.fill];
  svg.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, roughOptions(fill, seed)));
  const lines = shape.lines ?? [];
  const centreX = shape.x + shape.w / 2;
  const lineHeight = 24;
  const blockHeight = 28 + lines.length * lineHeight;
  let y = shape.y + (shape.h - blockHeight) / 2 + 24;
  if (shape.textTop === true) {
    y = shape.y + 44;
  }
  const texts = [addText(svg, centreX, y, shape.title, { size: 24 })];
  for (const line of lines) {
    y += lineHeight;
    texts.push(addText(svg, centreX, y, line, { size: 17 }));
  }
  return texts;
}

function drawFrame(svg, rc, shape, seed) {
  const options = roughOptions(undefined, seed);
  options.strokeLineDash = [10, 8];
  options.strokeWidth = 1.3;
  svg.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, options));
  return [addText(svg, shape.x + shape.w / 2, shape.y + 34, shape.title, { size: 22 })];
}

function drawChip(svg, rc, shape, seed) {
  const fill = COLORS[shape.fill];
  svg.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, roughOptions(fill, seed)));
  return [addText(svg, shape.x + shape.w / 2, shape.y + shape.h / 2 + 7, shape.text, { size: 19 })];
}

// A deleted part: a grey box struck through with two red lines.
function drawGone(svg, rc, shape, seed) {
  svg.appendChild(rc.rectangle(shape.x, shape.y, shape.w, shape.h, roughOptions(COLORS.gray, seed)));
  const texts = [addText(svg, shape.x + shape.w / 2, shape.y + shape.h / 2 + 6, shape.text, { size: 18, color: "#495057" })];
  const strike = { seed: seed + 1, roughness: 1.4, stroke: NOTE_RED, strokeWidth: 2.4 };
  svg.appendChild(rc.line(shape.x - 6, shape.y + 6, shape.x + shape.w + 6, shape.y + shape.h - 6, strike));
  svg.appendChild(rc.line(shape.x - 6, shape.y + shape.h - 6, shape.x + shape.w + 6, shape.y + 6, strike));
  return texts;
}

// The arrow bends through a point pushed sideways from the middle of the line.
function drawArrow(svg, rc, shape, seed) {
  const [x1, y1] = shape.from;
  const [x2, y2] = shape.to;
  const bend = shape.bend ?? 0;
  const dx = x2 - x1;
  const dy = y2 - y1;
  const length = Math.hypot(dx, dy);
  const midX = (x1 + x2) / 2 - (dy / length) * bend;
  const midY = (y1 + y2) / 2 + (dx / length) * bend;
  const options = { seed: seed, roughness: 1, bowing: 0.6, stroke: INK, strokeWidth: 1.8 };
  svg.appendChild(rc.curve([[x1, y1], [midX, midY], [x2, y2]], options));

  const angle = Math.atan2(y2 - midY, x2 - midX);
  const headLength = 16;
  for (const side of [-1, 1]) {
    const headAngle = angle + Math.PI + side * 0.45;
    const hx = x2 + Math.cos(headAngle) * headLength;
    const hy = y2 + Math.sin(headAngle) * headLength;
    svg.appendChild(rc.line(x2, y2, hx, hy, options));
  }

  if (shape.label === undefined) {
    return [];
  }
  return [addText(svg, shape.labelAt[0], shape.labelAt[1], shape.label, { size: 17, color: "#495057" })];
}

const DRAWERS = {
  box: drawBox,
  frame: drawFrame,
  chip: drawChip,
  gone: drawGone,
  arrow: drawArrow,
  label: (svg, rc, shape) => [addText(svg, shape.x, shape.y, shape.text, { size: shape.size, color: "#495057" })],
  note: (svg, rc, shape) => [addText(svg, shape.x, shape.y, shape.text, { size: 21, color: NOTE_RED })],
};

// The text nodes each shape drew, kept for the layout check.
const drawnShapes = new WeakMap();

function drawScene(svg, shapes) {
  if (svg.childNodes.length > 0) {
    return;
  }
  const rc = rough.svg(svg);
  const drawn = [];
  let seed = 1;
  for (const shape of shapes) {
    drawn.push({ shape, texts: DRAWERS[shape.kind](svg, rc, shape, seed) });
    seed += 3;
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

const slides = document.querySelectorAll(".slide");
const dots = document.getElementById("dots");
let current = 0;

for (let i = 0; i < slides.length; i++) {
  const dot = document.createElement("button");
  dot.setAttribute("aria-label", `Slide ${i + 1}`);
  dot.addEventListener("click", () => show(i));
  dots.appendChild(dot);
}

function show(index) {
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
  history.replaceState(null, "", `#${current + 1}`);
}

document.addEventListener("keydown", (event) => {
  if (event.key === "ArrowRight" || event.key === " " || event.key === "PageDown") {
    show(current + 1);
  }
  if (event.key === "ArrowLeft" || event.key === "PageUp") {
    show(current - 1);
  }
});

// Clicking the left third goes back, anywhere else goes forward. A click on a link opens the link.
document.getElementById("deck").addEventListener("click", (event) => {
  if (event.target.closest("a") !== null) {
    return;
  }
  const goBack = event.clientX < window.innerWidth / 3;
  show(goBack ? current - 1 : current + 1);
});

window.addEventListener("resize", () => {
  drawCardFrames(slides[current]);
});

// ?still turns off the fade between slides, for screenshots.
if (new URLSearchParams(location.search).has("still")) {
  document.body.classList.add("still");
}

// The font must load before the first drawing, or the labels measure in the fallback font.
document.fonts.load('20px "Virgil"').then(() => {
  if (new URLSearchParams(location.search).has("check")) {
    checkDeck();
    return;
  }
  const fromHash = Number(location.hash.slice(1)) - 1;
  show(Number.isInteger(fromHash) ? fromHash : 0);
});

// ?check lays out every slide, measures it, and writes the problems as JSON into
// <pre id="deck-check">, so a headless browser's --dump-dom can read them.
// It finds what a screenshot hides at a glance: text a few units wider than its box,
// a shape just outside the drawing, a title that wraps, a missing scene or tour.
const TEXT_PADDING = 6;
const OVERFLOW_TOLERANCE = 2;

function shapeName(shape) {
  return shape.title ?? shape.text ?? shape.label ?? shape.kind;
}

function insideDrawing(left, top, right, bottom) {
  return left >= 0 && top >= 0 && right <= SCENE_WIDTH && bottom <= SCENE_HEIGHT;
}

function checkShape(shape, texts) {
  const problems = [];
  const name = shapeName(shape);
  if (shape.kind === "arrow") {
    const [x1, y1] = shape.from;
    const [x2, y2] = shape.to;
    if (!insideDrawing(Math.min(x1, x2), Math.min(y1, y2), Math.max(x1, x2), Math.max(y1, y2))) {
      problems.push(`an arrow leaves the ${SCENE_WIDTH} by ${SCENE_HEIGHT} drawing`);
    }
  } else if (shape.w !== undefined && !insideDrawing(shape.x, shape.y, shape.x + shape.w, shape.y + shape.h)) {
    problems.push(`the ${shape.kind} "${name}" leaves the ${SCENE_WIDTH} by ${SCENE_HEIGHT} drawing`);
  }
  for (const text of texts) {
    const box = text.getBBox();
    if (!insideDrawing(box.x, box.y, box.x + box.width, box.y + box.height)) {
      problems.push(`the text "${text.textContent}" leaves the drawing`);
    }
    if (shape.w === undefined || shape.kind === "arrow") {
      continue;
    }
    if (text.getComputedTextLength() > shape.w - 2 * TEXT_PADDING) {
      problems.push(`the text "${text.textContent}" is wider than its ${shape.kind}`);
    }
    if (box.y < shape.y - OVERFLOW_TOLERANCE || box.y + box.height > shape.y + shape.h + OVERFLOW_TOLERANCE) {
      problems.push(`the text "${text.textContent}" sticks out of the top or bottom of its ${shape.kind}`);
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
  if (clawd !== null && TOURS[clawd.dataset.tour] === undefined) {
    problems.push(`TOURS has no tour named "${clawd.dataset.tour}"`);
  }
  const svg = slide.querySelector(".scene");
  if (svg !== null && SCENES[slide.dataset.scene] === undefined) {
    problems.push(`SCENES has no scene named "${slide.dataset.scene}"`);
  }
  for (const { shape, texts } of (svg === null ? undefined : drawnShapes.get(svg)) ?? []) {
    problems.push(...checkShape(shape, texts));
  }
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
