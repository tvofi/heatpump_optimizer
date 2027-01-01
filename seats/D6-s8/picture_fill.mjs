// D6-s8 (round 13): boxes of a documentation drawing that a browser paints solid black.
// Metric: rect elements at least 100 units wide whose computed fill is opaque black, per committed SVG.
// Cause, printed last: the style rules tests/setup_qa_render.mjs cuts out of the card source by pattern, in characters.
// Run from the tree root: node dev/audit/rounds/round13/D6/s8/picture_fill.mjs [--perturb]
// Expect: hydronic-single-buffer 30, hydronic-two-tank 0, hydronic-coil 0 (exact).
// --perturb gives the single-buffer drawing, in memory, the <style> block of hydronic-two-tank.svg: 30 falls to 0.
import fs from "node:fs";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const DIR = "docs/img/model/";
const style = (/<style>[\s\S]*?<\/style>/.exec(fs.readFileSync(DIR + "hydronic-two-tank.svg", "utf8")) || [""])[0];
const browser = await chromium.launch();
const page = await browser.newPage();
for (const name of ["hydronic-single-buffer", "hydronic-two-tank", "hydronic-coil"]) {
  let svg = fs.readFileSync(`${DIR}${name}.svg`, "utf8");
  if (process.argv.includes("--perturb") && name === "hydronic-single-buffer") svg = svg.replace(/<style>[\s\S]*?<\/style>/, () => style);
  await page.goto("about:blank");
  await page.setContent(`<body>${svg}</body>`);
  const n = await page.evaluate(() => [...document.querySelectorAll("svg rect")].filter((r) => {
    const s = getComputedStyle(r);
    return r.width.baseVal.value >= 100 && s.fill === "rgb(0, 0, 0)" && Number(s.fillOpacity) > 0.9 && Number(s.opacity) > 0.9;
  }).length);
  console.log(`RESULT ${name} black_boxes=${n} style_blocks=${(svg.match(/<style>/g) || []).length}`);
}
await browser.close();
const card = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
const cut = /cardSrc\.match\((\/.*?\/)\)/.exec(fs.readFileSync("tests/setup_qa_render.mjs", "utf8"))[1];
console.log(`RESULT renderer_css_chars=${((new RegExp(cut.slice(1, -1)).exec(card)) || [""])[0].length}`);
