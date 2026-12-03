// Records a scene frame by frame in headless Chrome and encodes it with ffmpeg.
//
//   node tools/record.mjs <scene-url> <out.mp4> [duration|auto] [fps]
//   node tools/record.mjs <scene-url> <prefix> 0 0 <t1,t2,...>     -> still PNGs out/<prefix>_<t>.png
//
// <scene-url> is relative to scenes/, e.g. "fx.html?fx=campfire&lang=en" or "neon.html?lang=en".
// Every scene exposes window.render(t) (draws the frame at t seconds) and window.DURATION.
// Chrome: set CHROME_PATH if it is not /usr/bin/google-chrome-stable.
import puppeteer from "puppeteer-core";
import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const [scene, out, dur = "auto", fps = "30", stills] = process.argv.slice(2);
if (!scene || !out) {
  console.error("usage: node tools/record.mjs <scene-url> <out.mp4> [duration|auto] [fps] [stills]");
  process.exit(1);
}

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome-stable",
  headless: true,
  args: ["--hide-scrollbars", "--force-color-profile=srgb"],
});
const page = await browser.newPage();
await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
await page.goto("file://" + path.join(ROOT, "scenes", scene));
await page.evaluate(() => document.fonts.ready);

if (stills) {
  for (const s of stills.split(",")) {
    await page.evaluate(t => window.render(t), Number(s));
    await page.screenshot({ path: path.join(ROOT, "out", `${out}_${s}.png`) });
  }
  await browser.close();
  process.exit(0);
}

const D = dur === "auto" ? await page.evaluate(() => window.DURATION) : Number(dur);
const n = Math.round(D * Number(fps));
console.log(`recording ${scene}: ${D.toFixed(2)}s, ${n} frames`);
const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", fps, "-c:v", "mjpeg", "-i", "-",
  "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-vf", "scale=in_range=full:out_range=tv,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
for (let f = 0; f < n; f++) {
  await page.evaluate(t => window.render(t), f / Number(fps));
  const buf = await page.screenshot({ type: "jpeg", quality: 95 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
  if (f % 300 === 0) console.log(`  frame ${f}/${n}`);
}
ff.stdin.end();
await new Promise(r => ff.on("close", r));
await browser.close();
