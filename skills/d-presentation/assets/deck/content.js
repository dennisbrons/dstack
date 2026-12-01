// The content of this deck: the drawings (SCENES).
// This example deck is about a made-up bookshop app. Replace all of it.

// Each scene is a list of shapes in a 1200 by 560 drawing.
// A slide shows the scene named by its data-scene attribute.
// A shape with step: n appears on the n-th click on its slide.
const SCENES = {
  map: [
    { kind: "chip", x: 265, y: 70, w: 180, h: 48, fill: "yellow", text: "typo search", step: 1 },
    { kind: "chip", x: 755, y: 70, w: 180, h: 48, fill: "yellow", text: "one-page pay", step: 1 },
    { kind: "ring", x: 735, y: 56, w: 220, h: 76, step: 1 },

    { kind: "box", x: 20, y: 150, w: 180, h: 84, fill: "gray", title: "Visit", lines: ["home page"] },
    { kind: "box", x: 265, y: 150, w: 180, h: 84, fill: "blue", title: "Search", lines: ["find a book"] },
    { kind: "box", x: 510, y: 150, w: 180, h: 84, fill: "blue", title: "Cart", lines: ["collect books"] },
    { kind: "box", x: 755, y: 150, w: 180, h: 84, fill: "blue", title: "Pay", lines: ["card, wallet"] },
    { kind: "box", x: 1000, y: 150, w: 180, h: 84, fill: "green", title: "Deliver", lines: ["post, pickup"] },
    { kind: "arrow", from: [200, 192], to: [265, 192] },
    { kind: "arrow", from: [445, 192], to: [510, 192] },
    { kind: "arrow", from: [690, 192], to: [755, 192] },
    { kind: "arrow", from: [935, 192], to: [1000, 192] },

    { kind: "box", x: 510, y: 268, w: 670, h: 84, fill: "violet", title: "order tracking", lines: ["one status, from the cart to the door"] },

    { kind: "frame", x: 20, y: 390, w: 1160, h: 150, title: "around the shop" },
    { kind: "chip", x: 60, y: 455, w: 240, h: 52, fill: "green", text: "tests run in 4 minutes" },
    { kind: "chip", x: 330, y: 455, w: 170, h: 52, fill: "red", text: "6 bug fixes" },
    { kind: "chip", x: 530, y: 455, w: 230, h: 52, fill: "blue", text: "new error dashboard" },
  ],

  pay: [
    { kind: "frame", x: 20, y: 10, w: 1160, h: 170, title: "before" },
    { kind: "box", x: 60, y: 76, w: 200, h: 76, fill: "gray", title: "cart" },
    { kind: "box", x: 340, y: 76, w: 200, h: 76, fill: "red", title: "address page" },
    { kind: "box", x: 620, y: 76, w: 200, h: 76, fill: "red", title: "card page" },
    { kind: "box", x: 900, y: 76, w: 240, h: 76, fill: "red", title: "confirm page" },
    { kind: "arrow", from: [260, 114], to: [340, 114] },
    { kind: "arrow", from: [540, 114], to: [620, 114] },
    { kind: "arrow", from: [820, 114], to: [900, 114] },

    { kind: "frame", x: 20, y: 210, w: 1160, h: 335, title: "now", step: 1 },
    { kind: "box", x: 60, y: 340, w: 200, h: 76, fill: "gray", title: "cart", step: 1 },
    { kind: "box", x: 400, y: 300, w: 400, h: 156, fill: "green", title: "one pay page", lines: ["address, card and confirm"], step: 1 },
    { kind: "box", x: 940, y: 340, w: 200, h: 76, fill: "gray", title: "order placed", step: 1 },
    { kind: "arrow", from: [260, 378], to: [400, 378], step: 1 },
    { kind: "arrow", from: [800, 378], to: [940, 378], step: 1 },
    { kind: "gone", x: 330, y: 480, w: 170, h: 46, text: "address page", step: 2 },
    { kind: "gone", x: 520, y: 480, w: 170, h: 46, text: "card page", step: 2 },
    { kind: "gone", x: 710, y: 480, w: 170, h: 46, text: "confirm page", step: 2 },
    { kind: "note", x: 960, y: 510, text: "deleted", step: 2 },
  ],

  fixes: [
    { kind: "chip", x: 20, y: 40, w: 570, h: 62, fill: "green", text: "the cart keeps its books after a login" },
    { kind: "chip", x: 610, y: 40, w: 570, h: 62, fill: "green", text: "search finds titles with an accent" },
    { kind: "chip", x: 20, y: 124, w: 570, h: 62, fill: "green", text: "a sold-out book shows as sold out" },
    { kind: "chip", x: 610, y: 124, w: 570, h: 62, fill: "green", text: "the receipt email has the right total" },
    { kind: "chip", x: 20, y: 208, w: 570, h: 62, fill: "green", text: "the back button keeps the search text" },
    { kind: "chip", x: 610, y: 208, w: 570, h: 62, fill: "green", text: "a pickup order shows the shop address" },
  ],
};
