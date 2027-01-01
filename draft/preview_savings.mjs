import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const src = readFileSync("tests/card_browser.mjs", "utf8");
const themes = { light: "--primary-text-color:#212121;--secondary-text-color:#727272;--primary-background-color:#fafafa;--card-background-color:#fff;--divider-color:#e0e0e0;--primary-color:#03a9f4",
  dark: "--primary-text-color:#e1e1e1;--secondary-text-color:#9b9b9b;--primary-background-color:#111;--card-background-color:#1c1c1c;--divider-color:#333;--primary-color:#03a9f4" };
const open = { month: "2026-01", baseline_sek: 275.76, actual_sek: 163.49, savings_sek: 112.27, savings_pct: 41, estimated: true, comfort_sek: 2.87, stored_heat_sek: 1.53, cheaper_hours_sek: 88.02, cooler_rooms_sek: 2.87, less_energy_sek: 19.85 };
const houses = { plain: open,
  wood: { ...open, savings_sek: 104.07, savings_pct: 38, comfort_sek: -2.87, cooler_rooms_sek: -2.87, stored_heat_sek: -1.53, less_energy_sek: 28.65, fuel_sek: { wood: 8.2 }, saving_wood_cost: "estimated" },
  hybrid: { ...open, savings_sek: 99.27, savings_pct: 36, fuel_sek: { hybrid: 13 }, saving_hybrid_cost: "estimated" },
  nosplit: { month: "2026-01", baseline_sek: 275.76, actual_sek: 163.49, savings_sek: null, savings_pct: null, estimated: true, old_basis: true } };
const browser = await chromium.launch();
for (const [theme, css] of Object.entries(themes)) for (const [size, w] of [["desktop", 1100], ["mobile", 375]]) for (const [house, row] of Object.entries(houses)) {
  const page = await browser.newPage({ viewport: { width: w, height: 620 }, deviceScaleFactor: 1, colorScheme: theme });
  await page.addScriptTag({ path: "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js" });
  const info = await page.evaluate(([css, row, dark]) => {
    const st = document.createElement("style"); st.textContent = `html{${css};background:var(--primary-background-color)}body{margin:8px;font-family:"Liberation Sans",Arial;color:var(--primary-text-color)}`; document.head.appendChild(st);
    const card = document.createElement("heatpump-optimizer-card"); document.body.appendChild(card);
    card.setConfig({ type: "custom:heatpump-optimizer-card" });
    card.hass = { language: "en", themes: { darkMode: dark }, states: { "sensor.heat_pump_optimizer_plan_monthly_savings": { entity_id: "sensor.heat_pump_optimizer_plan_monthly_savings", state: "1", attributes: { unit_of_measurement: "SEK", savings_months: [row] } } } };
    const styles = [...card.shadowRoot.querySelectorAll("style")].map((s) => s.textContent).join("\n");
    const box = document.createElement("div"); box.attachShadow({ mode: "open" }).innerHTML = `<style>${styles}</style><div style="background:var(--card-background-color);padding:12px">${card._savingsPageHtml()}</div>`;
    card.remove(); document.body.appendChild(box);
    return { parts: box.shadowRoot.querySelectorAll(".savings-parts tbody tr").length, over: document.documentElement.scrollWidth - innerWidth };
  }, [css, row, theme === "dark"]);
  await page.screenshot({ path: `${process.argv[2]}/${house}-${size}-${theme}.png` });
  console.log(house, size, theme, JSON.stringify(info)); await page.close();
}
await browser.close();
