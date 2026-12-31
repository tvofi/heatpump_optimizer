// Adversary for 99dfd93331: how the card on main already reads and re-serialises a dayless-first spec.
// Run from the repository root: node <this file>
const fs = require("fs");
const src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
const from = src.indexOf("function dayWord("), to = src.indexOf("/** The draft's quiet rows");
const api = new Function(src.slice(from, to) + "return {parseWindows, formatWindows};")();
const spec = "06:00-08:00, weekend 09:00-10:00";
console.log(JSON.stringify(api.parseWindows(spec)));
console.log(api.formatWindows(api.parseWindows(spec)));
