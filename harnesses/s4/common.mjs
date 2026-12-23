// Shared loader for the s4 verification harnesses. cwd = tree root.
import fs from "fs";
import vm from "vm";
import path from "path";
export const rig = await import(path.resolve("tests/card_rig.mjs"));
export const CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js";
export const src = fs.readFileSync(CARD, "utf8");
export const { ctx } = rig.makeCardContext();
export const Card = rig.loadCard(ctx, src);
export const NOW = Date.parse("2026-01-15T00:00:00Z");
ctx.Date = rig.frozenDateClass(Date, NOW);
export const run = (c) => vm.runInContext(c, ctx);
export const STRINGS = run("STRINGS");
export const call = (n, ...a) => run(n)(...a);
export const L = (k, v) => call("L", k, v);
export const setLang = (l) => run(`ACTIVE_LANG=${JSON.stringify(l)}`);
export const HOUR = rig.HOUR;
