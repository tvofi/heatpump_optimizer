// Render docs/img/setup/01-first-screen.png from the shipped English strings.
//
// The setup captures are renders, not screenshots of a live Home Assistant:
// this draws the config flow's first step (config.step.user) from
// translations/en.json and the manifest name, so the picture carries the
// step's own title, description, labels and help texts. Run it after a change
// to any of them:
//
//     node docs/img/setup/render_first_screen.mjs
//
// It needs Playwright with Chromium. It rewrites the PNG's height, so the
// width/height of the <img> in docs/index.html must follow what it prints.
import { readFileSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

// A CommonJS require, so a global install found through NODE_PATH resolves.
const { chromium } = createRequire(import.meta.url)("playwright");

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..", "..", "..");
const COMPONENT = join(ROOT, "custom_components", "heatpump_optimizer");
const OUT = join(HERE, "01-first-screen.png");

// The order and widget of each first-step field; the values shown are the
// defaults a new entry starts from.
const FIELDS = [
  ["name", "text", "Heat Pump Optimizer"],
  ["price_source", "select", "Tibber"],
  ["tibber_token", "text", ""],
  ["price_entity", "select", ""],
  ["weather_entity", "select", ""],
];

const CSS = `
body { margin: 0; background: #f8f8f8; font-family: 'Liberation Sans', Arial,
  Helvetica, sans-serif; color: #212121; }
.card { width: 504px; margin: 40px 60px; background: #fff; border-radius: 24px;
  padding: 28px 28px 24px; box-shadow: 0 12px 32px rgba(0,0,0,.08); }
.brand { display: flex; align-items: center; gap: 8px; color: #727272;
  font-size: 13px; }
.logo { width: 22px; height: 22px; border-radius: 50%;
  background: linear-gradient(135deg, #e3a33a, #2bb3d3); }
h1 { font-size: 22px; font-weight: 400; margin: 16px 0 14px; }
.desc { color: #616161; font-size: 14px; line-height: 21px; margin: 0 0 20px; }
label { display: block; font-size: 14px; margin: 0 0 6px; }
.box { height: 38px; border: 1px solid #8a8a8a; border-radius: 10px;
  display: flex; align-items: center; padding: 0 12px; font-size: 14px;
  justify-content: space-between; box-sizing: border-box; }
.chev { font-size: 12px; }
.help { color: #727272; font-size: 12px; line-height: 17px; margin: 8px 0 22px; }
.row { display: flex; justify-content: flex-end; }
.submit { background: #03a9f4; color: #fff; border-radius: 20px;
  padding: 10px 28px; font-size: 14px; letter-spacing: .06em; }
`;

const esc = (s) =>
  String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function page() {
  const en = JSON.parse(readFileSync(join(COMPONENT, "translations", "en.json"), "utf8"));
  const name = JSON.parse(readFileSync(join(COMPONENT, "manifest.json"), "utf8")).name;
  const step = en.config.step.user;
  const parts = [
    `<style>${CSS}</style><div class="card">`,
    `<div class="brand"><span class="logo"></span>${esc(name)}</div>`,
    `<h1>${esc(step.title)}</h1>`,
    `<p class="desc">${esc(step.description)}</p>`,
  ];
  for (const [key, kind, value] of FIELDS) {
    const chev = kind === "select" ? '<span class="chev">&#9662;</span>' : "";
    parts.push(
      `<label>${esc(step.data[key])}</label>` +
        `<div class="box"><span>${esc(value)}</span>${chev}</div>` +
        `<div class="help">${esc(step.data_description[key])}</div>`,
    );
  }
  parts.push('<div class="row"><span class="submit">SUBMIT</span></div></div>');
  return parts.join("");
}

const browser = await chromium.launch();
const tab = await browser.newPage({ viewport: { width: 680, height: 400 }, deviceScaleFactor: 2 });
await tab.setContent(page());
const card = await tab.locator(".card").boundingBox();
const height = Math.ceil(card.y + card.height + 40);
await tab.setViewportSize({ width: 680, height });
await tab.screenshot({ path: OUT });
await browser.close();
console.log(`${relative(ROOT, OUT)}: 1360x${height * 2}`);
