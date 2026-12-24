// LayoutEditor.evaluate, lifted from each card source, over cats.json and random drawings.
import fs from "node:fs";
const cats = JSON.parse(fs.readFileSync(process.argv[2]));
const lift = (src) => { const i = src.indexOf("  evaluate() {\n    const ed = this.edit;"); const j = src.indexOf("\n  }\n", i);
  return new Function("edgeKey", "edgeLabel", "L", "return function " + src.slice(i, j + 4).trim())(
    (e) => `${e[0]}>${e[1]}`, (k) => k, (k, a) => k + "|" + (a?.label ?? "")); };
const head = fs.readFileSync(process.argv[4], "utf8");
const arms = { base: fs.readFileSync(process.argv[3], "utf8"), head,
  "mutant A (selectable only)": head.replace("if (!entry.valid) {", "if (entry.selectable === false) {"),
  "mutant B (still ranked)": head.replace("entry;\n        continue;", "entry;") };
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const draws = [];
for (const catalog of cats) { const pipes = [...new Map(catalog.flatMap((l) => l.edges).concat([["heat_pump", "upper_zone"]]).map((e) => [e.join(">"), e])).values()];
  for (const l of catalog) { draws.push([catalog, l.edges]);
    for (let n = 0; n < 40; n++) { const s = new Map(l.edges.map((e) => [e.join(">"), e])); const k = 1 + Math.floor(rnd() * 4);
      for (let i = 0; i < k; i++) { const p = pipes[Math.floor(rnd() * pipes.length)]; const q = p.join(">"); s.has(q) ? s.delete(q) : s.set(q, p); }
      draws.push([catalog, [...s.values()]]); } }
  draws.push([catalog, []]); }
const res = {};
for (const [n, src] of Object.entries(arms)) { if (n[0] === "m" && src === head) throw new Error("plant did not apply"); const f = lift(src); let near = 0, bad = 0, badExtra = 0; const exact = [];
  for (const [catalog, edges] of draws) { const o = { edit: { edges }, host: { plan: { attrRaw: () => ({ catalog }) } } }; f.call(o); const [k, label] = o.edit.verdict.split(" ")[0].split("|").length > 1 ? o.edit.verdict.split("|") : [o.edit.verdict, ""];
    if (k === "setup.verdict_no_match") { near++; const l = catalog.find((c) => o.edit.verdict.startsWith(k + "|" + c.label)); if (!l.valid) bad++;
      const set = new Set(l.edges.map((e) => e.join(">"))); const extra = edges.map((e) => e.join(">")).filter((e) => !set.has(e)); if (extra.join() !== o.edit.invalid.join()) badExtra++; exact.push("near"); }
    else exact.push(o.edit.verdict + "/" + (o.edit.match?.key ?? "") + "/" + o.edit.invalid.length); }
  res[n] = exact; console.log(`${n}: ${draws.length} drawings, ${near} answered with a closest layout, ${bad} of them not storable, ${badExtra} with rejected pipes that disagree with it`); }
console.log("no-valid catalogs:", cats.filter((c) => !c.some((l) => l.valid)).length, "of", cats.length);
console.log("answers other than closest that differ, base to head:", res.base.filter((v, i) => v !== res.head[i]).length, "of", res.base.filter((v) => v !== "near").length);
