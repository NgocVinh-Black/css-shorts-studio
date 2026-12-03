// Writes code/<name>.html: the finished effect of scenes/fx/<name>.js as one plain page
// (HTML + CSS + JS), the file linked from each video's pinned comment.
//
//   node tools/export-html.mjs cr-slime cr-ghost ...
import fs from "node:fs";
for (const name of process.argv.slice(2)) {
  const window = {};
  new Function("window", "let FX;\n" + fs.readFileSync(`scenes/fx/${name}.js`, "utf8").replace("window.FX =", "FX = window.FX ="))(window);
  const FX = window.FX;
  const part = js => FX.steps.filter(s => !!s.js === js).map(s => FX.code.slice(s.from, s.to).join("\n")).join("\n");
  const css = part(false), script = part(true);
  fs.writeFileSync(`code/${name}.html`, `<!DOCTYPE html>
<!-- ${FX.hook.en.replace(/<[^>]+>/g, " - ").trim()}
     Video: https://www.youtube.com/@Zone-C.Official  ·  Based on patch-gg/pixelfx (MIT) -->
<html><head><meta charset="utf-8"><title>${name}</title>
<style>
body { margin: 0; height: 100vh; display: grid; place-items: center; background: #0d0b1a; }
body > div { zoom: 4; }  /* pixel art is drawn at 1x: show it 4x bigger */
${css}
</style></head>
<body>
${FX.html}
${script ? `<script>\n${script}\n</script>\n` : ""}</body></html>
`);
  console.log(`code/${name}.html`);
}
