// usage: node cmp.gen.mjs card.js out.json   (states and rig taken from main/tests)
import fs from "fs"; import os from "os"; import path from "path";
const T = os.homedir() + "/cardcmp/main/tests";
const [card, out] = process.argv.slice(2).map((p) => path.resolve(p));
let src = fs.readFileSync(T + "/card_drift.mjs", "utf8");
const must = (a, b) => { if (!src.includes(a)) throw new Error("anchor " + a); src = src.replace(a, () => b); };
src = src.slice(0, src.indexOf("// --- compare ----"));
must('"./card_rig.mjs"', JSON.stringify(T + "/card_rig.mjs"));
must("path.dirname(fileURLToPath(import.meta.url))", JSON.stringify(T));
must('fs.readFileSync(path.join(repo, CARD_PATH), "utf8")', `fs.readFileSync(${JSON.stringify(card)}, "utf8")`);
must('return serialize(result.shadowRoot, 0, []).join("\\n") + "\\n";', "return JSON.stringify(tree(result.shadowRoot));");
must("const dumpOf =", `function tree(n) {
  const attrs = {};
  for (const k of Object.keys(n).sort()) if (!NODE_INTERNALS.has(k) && typeof n[k] !== "function") attrs[k] = n[k];
  return { tag: n.tagName, attrs, classes: [...n.classList._s], dataset: { ...n.dataset },
    style: { ...n.style }, text: n._text || "", html: n._html || "", children: n.children.map(tree) };
}
const dumpOf =`);
must("const baseOut = await renderAll(makeSide(baseSrc, refName));", "");
src += `fs.writeFileSync(${JSON.stringify(out)}, JSON.stringify(Object.fromEntries(treeOut)));\n`;
const f = out + ".run.mjs"; fs.writeFileSync(f, src);
process.argv = [process.argv[0], f, fs.readFileSync(process.env.NULLREF_FILE, "utf8").trim()];
await import(f);
