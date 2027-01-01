// Dump the card's STRINGS dictionaries from the running module (production symbol STRINGS).
// Usage: node dump_strings.mjs <out.json>   (the card's own console banner goes to stdout)
import fs from "fs"; import vm from "vm";
import { makeCardContext, loadCard, CARD_PATH } from "../../../../../../tests/card_rig.mjs";
const { ctx } = makeCardContext(); loadCard(ctx, fs.readFileSync(CARD_PATH,"utf8"));
fs.writeFileSync(process.argv[2], vm.runInContext("JSON.stringify(STRINGS,(k,v)=>typeof v==='function'?'FN '+v:v)", ctx));
