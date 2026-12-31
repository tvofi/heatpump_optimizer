// Shared mount for verifier D4-1's own harnesses (not the finders' code): the shipped card in Chromium with Home Assistant's own Roboto.
// Env: NODE_PATH (playwright), HPO_PLANDATA (written by tests/plan_view.py), HPO_ROBOTO_DIR (Roboto-{Regular,Medium,Bold}.woff2 from the
// home-assistant-frontend wheel), HPO_PY (python for payloads). Run from the tree's root.
import { readFileSync } from "node:fs"; import { createRequire } from "node:module"; import { execFileSync } from "node:child_process"; import path from "node:path"; import os from "node:os";
export const { chromium } = createRequire(import.meta.url)("playwright");
export const rig = await import(path.join(process.cwd(), "tests/card_rig.mjs"));
export const CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js";
export const LANGS = ["da", "de", "en", "fi", "nb", "sv"];
export const plan = JSON.parse(readFileSync(process.env.HPO_PLANDATA, "utf8"));
export const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * 3600000;
const fdir = process.env.HPO_ROBOTO_DIR;
const FONT = [["Regular", 400], ["Medium", 500], ["Bold", 700]].map(([n, w]) => `@font-face{font-family:Roboto;font-weight:${w};src:url(data:font/woff2;base64,${readFileSync(`${fdir}/Roboto-${n}.woff2`).toString("base64")})}`).join("");
export const py = (code) => JSON.parse(execFileSync(process.env.HPO_PY, ["-c", `import sys,json;sys.path[:0]=['tests/hastub','custom_components']\nfrom heatpump_optimizer import topology as t, const as c\n${code}`], { encoding: "utf8", maxBuffer: 1 << 26 }));
export const states = () => ({ ...rig.planStates(plan), ...rig.setupSensorStates() });
export const PLAN = () => rig.DEFAULT_SPACE;
export async function mount(page, { st, lang = "en", locale, view, dark = false, config = {}, src, admin = true }) {
  await page.goto(`data:text/html,<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body></body></html>`); await page.clock.setFixedTime(FROZEN); await page.addScriptTag({ content: src || readFileSync(CARD, "utf8") });
  await page.evaluate(async ([font, s, l, loc, v, dk, cfg, adm]) => {
    const e = document.createElement("style"); e.textContent = `${font} html{--primary-text-color:${dk ? "#e1e1e1" : "#212121"};--secondary-text-color:${dk ? "#9b9b9b" : "#727272"};--card-background-color:${dk ? "#1c1c1c" : "#fff"};--primary-background-color:${dk ? "#111" : "#fafafa"};--divider-color:${dk ? "rgba(225,225,225,.12)" : "rgba(0,0,0,.12)"}} body{margin:8px;font-family:Roboto,sans-serif;font-size:14px;background:var(--primary-background-color)} ha-card{display:block;background:var(--card-background-color);color:var(--primary-text-color)}`; document.head.append(e);
    await Promise.all([400, 500, 700].map((w) => document.fonts.load(`${w} 14px Roboto`)));
    const c = document.createElement("heatpump-optimizer-card"); c.setConfig({ type: "custom:heatpump-optimizer-card", ...cfg });
    c.hass = { states: s, language: l, locale: loc || { language: l, number_format: "language", time_format: "language" }, user: { is_admin: adm }, themes: { darkMode: dk } };
    document.body.append(c); window.card = c;
    if (v) { c._onCardClick({}); if (v !== "plan") { c.dialog.page = v; c._render(); } }
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    if (!document.fonts.check("14px Roboto")) throw new Error("Roboto missing");
  }, [FONT, st, lang, locale, view, dark, config, admin]);
}
export const say = (n, v, u = "count") => console.log(`RESULT ${n}=${v} ${u}`);
export const tail = () => { say("thread_factor", 1, "ratio"); say("load1", os.loadavg()[0].toFixed(2), "load"); say("swapins", 0); };
