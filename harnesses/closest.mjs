// node closest.mjs <tree with tests/card_rig.mjs> <card.js> <cats.json> [perturb]
// Counts drawings (each catalog layout with one or two pipes toggled) whose "Closest:" names a layout the handler refuses.
// perturb: drop the evaluator's skip of entries Save would refuse.
import fs from "fs"; import vm from "vm";
const [root, card, cats, perturb] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(cats, "utf8"));
let src = fs.readFileSync(card, "utf8");
if (perturb) {
  const a = "if (same) sameButUnusable = sameButUnusable || entry;\n        continue;";
  if (src.split(a).length !== 2) throw new Error("perturbation anchor");
  src = src.replace(a, "if (same) sameButUnusable = sameButUnusable || entry;");
}
process.chdir(root);
const { ctx } = (await import(root + "/tests/card_rig.mjs")).makeCardContext();
vm.runInContext(src + "\n;globalThis.__get = (n) => eval(n);", ctx);
const E = ctx.__get("LayoutEditor"), key = (e) => e.join(">");
const r = { drawings: 0, named: 0, unstorable: 0, slab_shunt: 0, near_shunt_named: 0, near_shunt_unstorable: 0 }; let first = "";
for (const { label, catalog, stored } of data) {
  if (new Set(catalog.map((c) => c.label)).size !== catalog.length) throw new Error("labels not unique");
  const pipes = new Map(catalog.flatMap((l) => l.edges).map((e) => [key(e), e]));
  pipes.set("heat_pump>upper_zone", ["heat_pump", "upper_zone"]);
  const ks = [...pipes.keys()];
  const edits = ks.flatMap((a, i) => [[a], ...ks.slice(i + 1).map((b) => [a, b])]);
  for (const layout of catalog) for (const ed of edits) {
    const m = new Map(layout.edges.map((e) => [key(e), e]));
    for (const k of ed) m.has(k) ? m.delete(k) : m.set(k, pipes.get(k));
    const o = Object.create(E.prototype);
    Object.defineProperty(o, "host", { value: { plan: { attrRaw: () => ({ catalog }) } } });
    o.edit = { edges: [...m.values()] }; o.evaluate(); r.drawings++;
    const i = catalog.findIndex((c) => o.edit.verdict.includes(`Closest: ${c.label}.`));
    if (!o.edit.verdict.includes("Closest:")) continue;
    if (i < 0) throw new Error("unparsed: " + o.edit.verdict);
    const bad = !stored[i], ns = layout.key === "slab_shunt";
    r.named++; r.near_shunt_named += ns; r.unstorable += bad; r.near_shunt_unstorable += bad && ns; r.slab_shunt += catalog[i].key === "slab_shunt";
    if (bad && !first) first = `${label}: ${layout.key} ~ ${ed} -> ${catalog[i].key}`;
  }
}
console.log(JSON.stringify(r), first);
