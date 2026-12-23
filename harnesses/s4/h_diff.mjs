// Which of the 107 (language,key) texts changed or vanished between two trees. node <this> <otherTreeRoot>
import fs from "fs"; import vm from "vm"; import path from "path";
const CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js";
const tbl = (root) => { const s = fs.readFileSync(path.join(root, CARD), "utf8"); const a = s.indexOf("const STRINGS = {"), b = s.indexOf("\nlet ACTIVE_LANG"); const c = {}; vm.createContext(c); vm.runInContext(s.slice(a, b) + "\nglobalThis.S = STRINGS;", c); return c.S; };
const rep = fs.readFileSync("dev/audit/rounds/round12/D6/s4/REPORT.md", "utf8");
const list = [...rep.matchAll(/^\| `([\w.]+)` \|/gm)].map((m) => ["en", m[1]]).concat([...rep.matchAll(/^\| (sv|de|fi|nb|da) \| `([\w.]+)` \|/gm)].map((m) => [m[1], m[2]]));
const here = tbl("."), there = tbl(process.argv[2]);
let same = 0; for (const [l, k] of list) { if (here[l][k] === there[l][k]) same++; else console.log("CHANGED", l, k, JSON.stringify(there[l][k])); }
console.log("RESULT listed=" + list.length, "unchanged=" + same);
