// D6.M2 catch-up, round 12: two card findings, reproduced in real Chromium.
//
// Metric:
//   (a) escape_closes_view: of the three ways to open the slot menu (tap on an empty lane, right-click on a slot,
//       Enter on a focused slot), how many end with ONE Escape closing the enlarged view as well as the menu.
//       docs/dashboard-card.md states Escape dismisses the menu and returns focus: documented 0.
//   (b) legend_rows_375px: rows of legend chips in the enlarged view at 375x812. The doc states 1 (scrolled sideways).
// Command (export root):
//   NODE_PATH=$(npm root -g) node dev/audit/rounds/round12/D6/catchup-m2/findings_card.mjs [--perturb]
// Expected: escape_closes_view=3 (--perturb 0); legend_rows_375px=6 (--perturb 1; 10 chips on this plan).
// Null controls: Escape with no menu closes the view (1); an outside tap leaves it open (0); legend at 1100 px is
// unchanged by --perturb. --perturb rewrites the card's text in memory only: (a) the menu's Escape handler also
// calls preventDefault, (b) the phone nowrap rule loses its "ha-card " scope.
// Baseline: d8af6f3341834f62e33cd4fb592d1e2929ca4a17.
// The plan payload is tests/plan_view.py's, written to a private temp HPO_PLANDATA; the card's clock is frozen at
// the plan's first step.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../../../..");
const { planStates, DEFAULT_SPACE } = await import(path.join(repo, "tests/card_rig.mjs"));
const perturb = process.argv.includes("--perturb");
const tmp = mkdtempSync(path.join(tmpdir(), "findings-card-"));
let plan;
try {
  const HPO_PLANDATA = path.join(tmp, "plandata.json");
  execFileSync("python3", ["tests/plan_view.py"], { cwd: repo, stdio: "ignore",
    env: { ...process.env, HPO_PLANDATA, PYTHONPATH: "tests/hastub" } });
  plan = JSON.parse(readFileSync(HPO_PLANDATA, "utf8"));
} finally {
  rmSync(tmp, { recursive: true, force: true });
}

let src = readFileSync(path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"), "utf8");
function swap(from, to) {
  if (src.split(from).length !== 2) throw new Error(`perturbation anchor not unique or gone: ${from}`);
  src = src.replace(from, to);
}
if (perturb) {
  swap('if (ev.key !== "Escape") return;\n      stop(ev);\n      const origin = this.menuOrigin;',
    'if (ev.key !== "Escape") return;\n      stop(ev);\n      ev.preventDefault();\n      const origin = this.menuOrigin;');
  swap("ha-card .legend-chips { flex-wrap: nowrap;", ".legend-chips { flex-wrap: nowrap;");
}

const NOW = Date.parse(plan.space_plan.forecast[0].t);
const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium" });

async function open(width = 1100, height = 860) {
  const context = await browser.newContext({ viewport: { width, height }, timezoneId: "UTC" });
  await context.clock.setFixedTime(NOW);
  const page = await context.newPage();
  await page.goto("about:blank");
  await page.addScriptTag({ content: src });
  await page.evaluate((states) => {
    const card = document.createElement("heatpump-optimizer-card");
    card.style.display = "block";
    document.body.appendChild(card);
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    card.hass = { states, language: "en" };
    window.__card = card;
  }, planStates(plan));
  // The card's own header button, as a user opens the view.
  await page.locator("heatpump-optimizer-card button.expand").click();
  await page.waitForTimeout(150);
  return page;
}

const state = (page) => page.evaluate(() => {
  const root = window.__card.shadowRoot;
  return { view: !!root.querySelector("dialog[open]"), menu: !!root.querySelector(".slot-menu") };
});

/** Client coordinates of an editable slot's middle and of an empty point on the same lane. */
const points = (page) => page.evaluate(() => {
  const root = window.__card.shadowRoot;
  const svg = root.querySelector("dialog[open] .chartwrap svg");
  svg.scrollIntoView({ block: "center" });
  // A slot the pointer really lands on (the lane labels cover the leftmost ones).
  const uncovered = (h) => { const r = h.getBoundingClientRect(); return root.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === h; };
  const hits = [...svg.querySelectorAll(".slot-hit")].filter(uncovered);
  if (!hits.length) throw new Error("no editable slot in this plan");
  const channel = hits[0].dataset.channel;
  const lane = svg.querySelector(`.lane[data-channel=${channel}]`).getBoundingClientRect();
  const y = lane.top + lane.height / 2;
  let empty = null;
  for (let x = lane.left + 20; x < lane.right - 20 && !empty; x += 7) {
    const e = root.elementFromPoint(x, y);
    if (e && e.classList.contains("lane")) empty = { x, y };
  }
  const r = hits[0].getBoundingClientRect();
  return { empty, slot: { x: r.left + r.width / 2, y: r.top + r.height / 2 }, channel };
});

const openers = {
  tap: async (page, p) => page.mouse.click(p.empty.x, p.empty.y),
  right: async (page, p) => page.mouse.click(p.slot.x, p.slot.y, { button: "right" }),
  enter: async (page, p) => {
    await page.evaluate((ch) => window.__card.shadowRoot.querySelector(`dialog[open] .slot-hit[data-channel="${ch}"]`).focus(), p.channel);
    await page.keyboard.press("Enter");
  },
};

let closed = 0;
const detail = [];
for (const [name, opener] of Object.entries(openers)) {
  const page = await open();
  await opener(page, await points(page));
  await page.waitForTimeout(80);
  const before = await state(page);
  if (!before.menu || !before.view) throw new Error(`${name}: menu did not open`);
  await page.keyboard.press("Escape");
  await page.waitForTimeout(150);
  const after = await state(page);
  if (after.menu) throw new Error(`${name}: Escape did not dismiss the menu`);
  closed += after.view ? 0 : 1;
  detail.push(`${name}=${after.view ? "open" : "closed"}`);
  await page.context().close();
}
console.log(`RESULT escape_closes_view=${closed} count (${detail.join(" ")})`);

{
  const page = await open();
  await page.keyboard.press("Escape");
  await page.waitForTimeout(150);
  console.log(`RESULT null_escape_no_menu_closes_view=${(await state(page)).view ? 0 : 1} count`);
  await page.context().close();
}
{
  const page = await open();
  await openers.right(page, await points(page));
  await page.waitForTimeout(80);
  await page.locator("heatpump-optimizer-card dialog .dlg-head .title").click();
  await page.waitForTimeout(150);
  const s = await state(page);
  console.log(`RESULT null_outside_tap_closes_view=${s.view ? 0 : 1} count (menu_still_shown=${s.menu ? 1 : 0})`);
  await page.context().close();
}

for (const [name, width, height] of [["375px", 375, 812], ["1100px", 1100, 860]]) {
  const page = await open(width, height);
  const m = await page.evaluate(() => {
    const root = window.__card.shadowRoot;
    const chips = root.querySelector("dialog[open] .legend-chips");
    const dialog = root.querySelector("dialog");
    return {
      rows: new Set([...chips.children].map((c) => Math.round(c.getBoundingClientRect().top))).size,
      chips: chips.children.length, wrap: getComputedStyle(chips).flexWrap,
      scrolls: chips.scrollWidth > chips.clientWidth, inHaCard: !!dialog.closest("ha-card"),
      sibling: dialog.parentNode === root && root.querySelector("ha-card").parentNode === root,
      modal: dialog.matches(":modal"),
    };
  });
  console.log(`RESULT legend_rows_${name}=${m.rows} rows (chips=${m.chips} flex_wrap=${m.wrap} scrolls_sideways=${+m.scrolls}`
    + ` dialog_in_ha_card=${+m.inHaCard} dialog_sibling_of_ha_card=${+m.sibling} modal=${+m.modal})`);
  await page.context().close();
}
await browser.close();
