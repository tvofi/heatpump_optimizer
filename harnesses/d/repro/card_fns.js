// Loads named functions out of the card source, run from the repository root.
const fs = require("fs");
const src = fs.readFileSync("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", "utf8");
const grab = (re) => { const m = re.exec(src); if (!m) throw new Error("missing " + re); return m[0]; };
const fns = ["hourOf", "dayWord", "dayList", "daySelector", "parseWindows", "windowRange", "formatWindows",
  "windowsOnDay", "quietOverlapProblem", "displayWindows", "hhmmToHour", "daysNamed", "hourInRange", "clockInDemandWindow"];
const code = grab(/^const DAY_TOKENS = .*$/m) + "\n"
  + fns.map((f) => grab(new RegExp(`^function ${f}\\([\\s\\S]*?^}$`, "m"))).join("\n");
module.exports = new Function(code + `\nreturn {${fns.join(",")}};`)();
