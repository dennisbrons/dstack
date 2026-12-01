# Deck format

The deck is a folder with `index.html`, `content.js`, `style.css`, `deck.js`, `vendor/`, and `clawd.js` for the rare deck with Clawd. Edit `index.html` and `content.js`. Add CSS to `style.css` only for a layout that this page does not cover. Keep `vendor/` as it is: it holds Rough.js, the Virgil font and their licenses, so the deck runs without a network.

Arrow keys or a click move forward: first through the slide's steps, then to the next slide. A click on the left third goes back a step. A click on a link opens the link. `#4` in the URL opens slide 4.

## Slide layouts

Every slide is a `<section class="slide" data-scene="NAME">`.

| Layout | Markup |
| --- | --- |
| Title or closing | `class="slide center"`, then `.eyebrow`, `h1.title`, `.byline` |
| Drawing | `.eyebrow`, `h1`, optional `p.lede`, then `<svg class="scene" viewBox="0 0 1200 560">`. The scene comes from `SCENES[NAME]`. |
| Drawing with numbers | The drawing layout, then `div.stats` with three `<div><b>number</b><span>what it counts</span></div>`. Add `class="add"` or `class="del"` to the `b` for green or red. |
| Before and now text | `div.compare` with two `div.card`, `data-tone="red"` and `data-tone="green"` |
| Cards | `div.verdict` (two by two) or `div.verdict row` (three in a row) with `div.card` |

A card is:

```html
<div class="card" data-tone="green">
  <svg class="card-frame" aria-hidden="true"></svg>
  <span class="stamp" aria-hidden="true">approved</span>
  <h2>Heading</h2>
  <p>One or two sentences.</p>
</div>
```

`data-tone` is `green`, `red` or `blue`. `style.css` sets each tone's two colors once, and the heading and the frame both take the tone's color. Leave the heading color alone, and pick the tone for the card's meaning: green for a result, red for a problem or a deviation, blue for neutral information. The `stamp` is optional. It appears when a tour step names the card in `stamp`.

Keep the `h1` on one line and use at most one `p.lede`.

End a slide that shows numbers or claims with its sources, as the last child:

```html
<p class="sources">Sources: <a href="https://github.com/org/repo/pull/412">PR 412</a>, <a href="https://org.atlassian.net/browse/PROJ-7">PROJ-7</a></p>
```

Link only URLs you saw. A source without a URL, such as a dashboard you read, is plain text.

## Scenes

A scene is a list of shapes in a drawing of 1200 by 560 units. Keep every shape inside that area. Later shapes draw on top of earlier ones.

| Kind | Fields | Use |
| --- | --- | --- |
| `box` | `x, y, w, h, fill, title`, optional `lines` (small text under the title), `textTop` | A step or a part |
| `circle` | `x, y` (the centre), `r, fill`, optional `title, lines` | A step in a loop, or a node |
| `diamond` | `x, y, w, h, fill, title`, optional `lines` | A decision |
| `chip` | `x, y, w, h, fill, text` | A short label, or one line of a list |
| `frame` | `x, y, w, h, title` | A dashed group, such as "before" and "now" |
| `gone` | `x, y, w, h, text` | A deleted part, struck through in red |
| `code` | `x, y, w, h, lines: [{ text, tone }]`, optional `size` | Lines of code or a rule. `tone` is `add` (green) or `del` (red) |
| `poly` | `points: [[x, y], ...], fill` | Any shape: a funnel, an iceberg, a warning sign |
| `line` | `points`, optional `stroke`, `width`, `dash`, `curve` | A line or a wave, such as a water line or an axis |
| `dots` | `x, y, cols, r, groups: [{ count, fill }]`, optional `gap` | A grid of dots, one per item, filled group by group |
| `person` | `x, y` (the feet), optional `h, fill, label` | A stick figure for a reviewer or an admin |
| `ring` | `x, y, w, h`, optional `color` | An orange ring around the thing to look at. It draws itself when its step appears |
| `arrow` | `from: [x, y], to: [x, y]`, optional `bend`, `dash`, `stroke`, `label` with `labelAt: [x, y]` | A flow or a message |
| `label` | `x, y, text, size`, optional `anchor` | Gray handwriting, centred on `x` |
| `text` | `x, y, text`, optional `size, anchor` | Black handwriting, such as a big number or a name |
| `note` | `x, y, text`, optional `anchor` | Red handwriting for a problem, centred on `x` |

Any shape also takes `step` (see Steps) and `rotate`, in degrees around its centre, for a tilted sticky note.

`stroke` is `ink`, `blue`, `green`, `red`, `gray` or `orange`.

`fill` is `blue`, `green`, `violet`, `yellow`, `red` or `gray`. Use gray for inputs and outputs, blue for steps, green for results, red for problems, yellow for settings or highlights, and violet for a part that spans steps. Keep that meaning on every slide of the deck. Put `label` and `note` text on the off-white paper, not on a filled shape, so gray and red handwriting never sits on another color.

Text does not wrap. A box title takes about 12 units for each character and a small line or a chip about 10, so a 200-unit box holds a title of about 15 characters. A circle's text gets 1.7 times its radius and a diamond's 0.6 times its width. Widen the shape or shorten the text. `check_deck.py` measures every text against its shape, so it finds the ones that are a few units too wide.

## Steps

A shape with `step: n`, or an HTML element with `data-step="n"`, appears on the n-th click on its slide. Step 0, the default, is what the slide shows when it opens. Use steps 1, 2, 3 in order, with no gaps: `?check` reports a click that shows nothing. Going back from a slide's first step opens the previous slide with all its steps shown.

Plan the steps in the order you will talk, and give each step one thing to look at. Put a `ring` in the step that holds the point of the slide. A `.stats` block or a card with `data-step` fades in on its click, which keeps the numbers out of the way until you get to them.

## Clawd, on request

Add the Clawd mascot only when the developer asks for it. Then add `<script src="clawd.js"></script>` after `deck.js` in `index.html`, put one Clawd element as the first child of each slide, and define `const TOURS = { ... }` in `content.js`:

```html
<span class="clawd" data-clawd data-tour="NAME" role="img" aria-label="What Clawd does"></span>
```

Leave the space between the heading and the drawing free, because that is where Clawd walks. A tour is a list of steps, and the last step holds until the slide is shown again.

| Field | Meaning |
| --- | --- |
| `ms` | How long the step lasts |
| `mode` | What Clawd does |
| `at` | A point where Clawd appears when the step starts. The first step needs it. |
| `to` | A point Clawd moves to during the step |
| `arc` | The height of the hop on the way |
| `say` | The text of the speech bubble |
| `stamp` | The index of a card to stamp |

A point is `{ svg: [x, y] }` in the drawing, `{ card: index }` on top of a card, or `{ rel: [x, y] }` as a share of the slide's width and height. Clawd's feet stand on the point, so use the top edge of a box.

Modes: `ready`, `walk`, `run`, `sweat`, `tired`, `juggle`, `bonk`, `think`, `wave`, `hammer`, `stamp`, `dance`, `party`.

Clawd is about 100 units tall in a drawing and the bubble sits above it. In the last step, put Clawd where it and its bubble cover no text, or leave `say` out of the last step.

## URL options

| Option | Effect |
| --- | --- |
| `?still` | Turns off the fades |
| `?end` | Opens every slide with all its steps shown, for screenshots |
| `?at=<ms>` | Starts the first Clawd tour that far in, to show its last pose. It also shows all steps |
| `?check` | Lays out every slide, measures it and writes the problems as JSON into `<pre id="deck-check">`. `check_deck.py` reads it. |
