#!/usr/bin/env node
/**
 * Measure Lovelace card retained JS heap across repeated hass updates and
 * disconnect/reconnect cycles with explicit GC.
 *
 * Metric: V8 heapUsed delta after forced GC across 400 hass updates,
 * 100 disconnect/connect cycles, and a second 400-update window.
 * Command: node --expose-gc dev/audit/rounds/round13/D9/s2-twin/h_card_retained.mjs
 * Expected: heapUsed flattens near zero growth after warm-up; no observer leak.
 * Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
 * Machine: Linux x86_64, 4 vCPU, 15 GiB RAM (shared cloud container).
 */
import fs from "node:fs";
import vm from "node:vm";
import * as rig from "../../../../../../tests/card_rig.mjs";

const code = fs.readFileSync(rig.CARD_PATH, "utf8");
const made = rig.makeCardContext({ width: 800, height: 600 });
const ctx = made.ctx || made;
vm.runInContext(code, ctx);
const Card = ctx.customElements.get(rig.CARD_TAG);

const makeForecast = (base) =>
  Array.from({ length: 96 }, (_, i) => ({
    time: new Date(base + i * 900000).toISOString(),
    indoor_temp: 20 + Math.sin(i / 8),
    outdoor_temp: 2 + Math.cos(i / 12),
    dhw_temp: 50,
    price: 1.0,
    power_kw: 1.5,
  }));

const makeHass = (t) => {
  const fc = makeForecast(t);
  return {
    states: rig.planStates({
      space_plan: { slots: [], forecast: fc },
      dhw_plan: { slots: [], forecast: fc },
      current_time: new Date(t).toISOString(),
    }),
    config: { unit_system: { temperature: "°C" }, currency: "SEK" },
    locale: { language: "en" },
    callWS: async () => [],
    callApi: async () => [],
    callService: async () => {},
  };
};

const el = new Card();
el.setConfig({ type: "custom:" + rig.CARD_TAG });
el.connectedCallback();
const base = Date.now();
for (let i = 0; i < 50; i++) el.hass = makeHass(base + i * 600000);
if (global.gc) { global.gc(); global.gc(); }
const h1 = process.memoryUsage().heapUsed;
for (let i = 50; i < 450; i++) el.hass = makeHass(base + i * 600000);
if (global.gc) { global.gc(); global.gc(); }
const h2 = process.memoryUsage().heapUsed;
for (let i = 0; i < 100; i++) {
  el.disconnectedCallback();
  el.connectedCallback();
  el.hass = makeHass(base + (500 + i) * 600000);
}
if (global.gc) { global.gc(); global.gc(); }
const h3 = process.memoryUsage().heapUsed;
for (let i = 0; i < 400; i++) el.hass = makeHass(base + (600 + i) * 600000);
if (global.gc) { global.gc(); global.gc(); }
const h4 = process.memoryUsage().heapUsed;
el.disconnectedCallback();
if (global.gc) { global.gc(); global.gc(); }
const h5 = process.memoryUsage().heapUsed;

console.log(`RESULT card_bytes=${code.length} B`);
console.log(`RESULT gc_available=${global.gc ? 1 : 0} flag`);
console.log(`RESULT heap_after_warmup=${h1} B`);
console.log(`RESULT heap_after_400a=${h2} B`);
console.log(`RESULT delta_400a=${h2 - h1} B`);
console.log(`RESULT heap_after_100_cycles=${h3} B`);
console.log(`RESULT delta_100_cycles=${h3 - h2} B`);
console.log(`RESULT heap_after_400b=${h4} B`);
console.log(`RESULT delta_400b=${h4 - h3} B`);
console.log(`RESULT delta_400b_per_update=${((h4 - h3) / 400).toFixed(2)} B/update`);
console.log(`RESULT heap_after_disconnect=${h5} B`);
console.log(`RESULT delta_after_disconnect=${h5 - h1} B`);
