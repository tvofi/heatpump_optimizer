import fs from "fs";
import { classify } from "./cmp.class.mjs";
const base = JSON.parse(fs.readFileSync("out/base.json")), all = JSON.parse(fs.readFileSync("out/all4.json"));
const S = "expanded_plan";
const run = (label, re, rep) => {
  const t = JSON.parse(all[S]); let hit = "";
  const walk = (n) => { if (!hit && re.test(n.html)) { n.html = n.html.replace(re, (...m) => { hit = m[0]; return rep(...m); }); return; } n.children.forEach(walk); };
  walk(t);
  const r = classify(base, { ...all, [S]: JSON.stringify(t) });
  console.log(label, "planted at", JSON.stringify(hit.slice(0, 70)), "->", S, r.res[S], "c=" + r.c.length);
  for (const d of r.c) console.log("   before", JSON.stringify(d.x), "\n   after ", JSON.stringify(d.y));
};
run("ATTR-VALUE", /aria-label="[^"]+"/, (m) => m.slice(0, -1) + 'X"');
run("TEXT-BLANK", />[^<>\s]+ [^<>]*</, (m) => m.replace(" ", "  "));
run("QUOTED-BLANK", /title="[^" ]+ [^"]*"/, (m) => m.replace(" ", "  "));
run("CONTROL-between-attrs", /" aria-label=/, (m) => m.replace('" ', '"   '));
