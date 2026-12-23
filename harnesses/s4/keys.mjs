import fs from "fs";
import { STRINGS } from "./common.mjs";
const rep = fs.readFileSync("dev/audit/rounds/round12/D6/s4/REPORT.md","utf8");
const en=[...rep.matchAll(/^\| `([\w.]+)` \|/gm)].map(m=>m[1]);
const tr=[...rep.matchAll(/^\| (sv|de|fi|nb|da) \| `([\w.]+)` \|/gm)].map(m=>[m[1],m[2]]);
console.log("COUNT",en.length,tr.length);
for(const k of en) console.log("en",k,JSON.stringify(STRINGS.en[k]));
for(const [l,k] of tr) console.log(l,k,JSON.stringify(STRINGS[l][k]),"| en:",JSON.stringify(STRINGS.en[k]));
