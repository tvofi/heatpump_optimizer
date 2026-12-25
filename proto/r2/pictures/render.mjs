// node render.mjs CONFIGS.json OUTDIR -- the card's process view per config, as PNG + .svg.html + css.txt.
// Mechanism copied from tests/card_browser.mjs processMatrix.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { planStates, setupSensorStates, DEFAULT_SPACE, HOUR } from "TREE/tests/card_rig.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const repo = "TREE";
const here = path.dirname(new URL(import.meta.url).pathname);
const [cfgFile, out] = process.argv.slice(2);
const env = { ...process.env, PYTHONDONTWRITEBYTECODE: "1" };
const planPath = path.join(here, "plan.json");
if (!existsSync(planPath)) {
  execFileSync("python3", ["tests/plan_view.py"], { cwd: repo, stdio: "ignore",
    env: { ...env, PYTHONPATH: "tests/hastub", TMPDIR: here, HPO_PLANDATA: planPath } });
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const rows = JSON.parse(readFileSync(cfgFile, "utf8"));
const topos = JSON.parse(execFileSync("python3", ["-c",
  "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];"
  + "from heatpump_optimizer.topology import describe_setup;"
  + "print(json.dumps([describe_setup(r['config']) for r in json.loads(sys.argv[1])]))",
  JSON.stringify(rows)], { cwd: repo, env, encoding: "utf8", maxBuffer: 64 << 20 }));

// HA's default light theme tokens, as in card_browser.mjs.
const THEME = `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
  --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
  --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`;
const CLASSES = ["pv-vessel-fill", "pv-vessel-tint", "pv-vessel-shade", "pv-eq", "pv-coil", "pv-probe", "pv-hero", "pv-cap", "pv-line",
  "pv-pipe", "pv-side-supply", "pv-side-return", "pv-side-potable", "pv-side-recirc", "pv-mains", "pv-casing", "pv-core", "pv-dots", "pv-bg"];

mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const css = [];
try {
  for (const [i, row] of rows.entries()) {
    const ctx = await browser.newContext({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2,
      colorScheme: "light", reducedMotion: "reduce" });
    await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
    const page = await ctx.newPage();
    page.on("pageerror", (e) => { console.error(String(e)); process.exitCode = 1; });
    await page.goto("about:blank");
    await page.addScriptTag({ path: path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js") });
    const states = { ...planStates(plan), ...setupSensorStates(), ...row.states };
    states[DEFAULT_SPACE].attributes = { ...states[DEFAULT_SPACE].attributes,
      setup_topology: topos[i], dhw_heating_active: false, dhw_setpoint: 55 };
    await page.evaluate(([theme, st]) => {
      const style = document.createElement("style");
      style.textContent = `html{${theme};background:var(--primary-background-color)}`
        + `body{margin:0;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}`
        + `heatpump-optimizer-card{display:block}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en", themes: { darkMode: false } };
      card._onCardClick({});
      card.dialog.page = "setup";
      card.setupView = "process";
      card._render();
      window.__card = card;
    }, [THEME, states]);
    await page.waitForTimeout(200);
    const svg = page.locator("heatpump-optimizer-card .pv-svg");
    await svg.screenshot({ path: path.join(out, `${row.name}.png`) });
    writeFileSync(path.join(out, `${row.name}.svg.html`), await svg.evaluate((n) => n.outerHTML));
    css.push(`== ${row.name} ==`, await page.evaluate((classes) => {
      const root = window.__card.shadowRoot;
      const svgEl = root.querySelector(".pv-svg");
      const sheets = [...root.querySelectorAll("style")].flatMap((s) => [...s.sheet.cssRules]);
      const lines = [];
      for (const c of classes) {
        const re = new RegExp(`\\.${c}(?![\\w-])`);
        for (const r of sheets) if (r.selectorText && re.test(r.selectorText)) lines.push(`rule  ${r.cssText}`);
        const seen = new Set();
        for (const el of svgEl.querySelectorAll(`.${c}`)) {
          const s = getComputedStyle(el);
          const font = el.tagName === "text" ? ` font=${s.fontSize}/${s.fontWeight}` : "";
          seen.add(`${el.tagName} class="${el.getAttribute("class")}" fill=${s.fill} stroke=${s.stroke} stroke-width=${s.strokeWidth} opacity=${s.opacity} dash=${s.strokeDasharray}${font}`);
        }
        lines.push(...(seen.size ? [...seen].map((x) => `  .${c}: ${x}`) : [`  .${c}: (not in this render)`]));
      }
      for (const g of svgEl.querySelectorAll("linearGradient")) {
        lines.push(`gradient #${g.id}: ` + [...g.querySelectorAll("stop")].map((s) => {
          const cs = getComputedStyle(s);
          return `${s.getAttribute("offset")} ${cs.stopColor} a=${cs.stopOpacity}`;
        }).join(" | "));
      }
      const dlg = root.querySelector("dialog[open]");
      lines.push(`background: page=${getComputedStyle(document.documentElement).backgroundColor} dialog=${getComputedStyle(dlg).backgroundColor} .pv-bg=${getComputedStyle(svgEl.querySelector(".pv-bg")).fill}`);
      lines.push("TEXTS: " + [...svgEl.querySelectorAll("text")].map((t) => t.textContent).join(" ; "));
      return lines.join("\n");
    }, CLASSES));
    await ctx.close();
  }
} finally {
  await browser.close();
}
writeFileSync(path.join(out, "css.txt"), css.join("\n") + "\n");
