// Copy this file to scenes/fx/<name>.js, then: tools/preview.sh <name> en 1 10 20  and  tools/build.sh <name>
//
// The asset on screen is styled ONLY by the CSS in `code`, typed live: each line takes effect when it is typed.
// So keep every line <= 42 characters, and make the finished CSS work on its own when pasted into a page.
window.FX = {
  file: "effect.css",                 // name in the code window's title bar
  w: 240, h: 240,                     // size of the box the html is placed in (px)
  bgGlow: "rgba(255,150,40,.14)",     // tint of the glow behind the asset
  hook: { en: "Effect Name<small>pure CSS, no images</small>", vi: "Tên hiệu ứng<small>100% CSS, không cần ảnh</small>" },
  gameSub: { en: "subtitle in the game scene", vi: "phụ đề ở cảnh game" },
  heroHook: { y: 980, s: 2 },          // position (center y) and scale in the intro
  heroCode: { y: 540, s: 1.4 },        // ... while the code is typed
  heroOutro: { y: 1150, s: 1.4 },      // ... in the ending
  html: `<div class="thing"><i></i></div>`,
  code: [
    ".thing {",
    "  width: 240px; height: 240px;",
    "  background: #f5b700;",
    "  animation: pulse 1s infinite alternate;",
    "}",
    "@keyframes pulse {",
    "  to { transform: scale(1.1); }",
    "}",
  ],
  // steps: line ranges [from, to) of `code`, each with a label pill
  steps: [
    { from: 0, to: 5, label: { en: "1. The shape", vi: "1. Hình dạng" } },
    { from: 5, to: 8, label: { en: "2. Make it move", vi: "2. Cho nó chuyển động" } },
  ],
  // optional: animations that must stay in step with another one start on its clock
  // clock: { glow: "pulse" },
  game: [ { x: 540, y: 1300, s: 1.2 } ], // copies placed in the "drop it into your game" scene
  // gameHTML: `...`                    // optional custom game backdrop (default: ground + stars)
  // cps: 58, hold: 2, gameDur: 5       // typing speed (chars/s), pause after the code, game scene length
};
