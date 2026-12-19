// Harness A02 C1: comments in heatpump-optimizer-card.js that the code they sit on contradicts.
// Run from the repo root:  node $OUT/harness/A02/c1_false_comments.mjs --root .
// Key: each arm is (comment text still present at its site) AND (the executed/evaluated code
// disagrees with it). Fixing either the comment or the code drops the arm. The card is loaded
// in a vm context through tests/card_rig.mjs (makeCardContext), the same realm tests/card.mjs uses.
// Prints RESULT c1_false_units=<n> (contradicted comment units) and RESULT null_contradicted=<n>
// over arms where comment and code agree (the null control; must be 0).
import fs from "fs";
import vm from "vm";
import path from "path";

const root = process.argv.includes("--root") ? process.argv[process.argv.indexOf("--root") + 1] : ".";
const rig = await import(path.resolve(root, "tests/card_rig.mjs"));
const F = path.join(root, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js");
const src = fs.readFileSync(F, "utf8");
const lines = src.split("\n");
const ctx = rig.makeCardContext().ctx;
const log = console.log; console.log = () => {}; console.info = () => {};
vm.runInContext(src, ctx);
console.log = log;
const ev = (s) => vm.runInContext(s, ctx);
const has = (s) => src.includes(s);
const lineOf = (s) => lines.findIndex((l) => l.includes(s));
const nextCode = (i) => { let j = i + 1; while (j < lines.length && (/^\s*(\/\/|\*|\/\*)/.test(lines[j]) || !lines[j].trim())) j++; return lines[j] || ""; };
const nextCodeAfterBlock = (marker) => { const i = lineOf(marker); return i < 0 ? null : nextCode(i); };

const arms = [
  ["L35 i18n: 'a Swedish and a German translation'",
    () => has("a Swedish and a German translation") && ev("Object.keys(STRINGS).length") > 3,
    () => `STRINGS languages: ${ev("Object.keys(STRINGS).join(',')")}`],
  ["L7921 D4-02: 'dialog's 12 px font floor 0.32em'",
    () => has("dialog's 12 px font floor 0.32em") && ev("DIALOG_FONT_PX_MIN") !== 12 && src.split("0.32em").length === 2,
    () => `DIALOG_FONT_PX_MIN=${ev("DIALOG_FONT_PX_MIN")}; '0.32em' occurrences outside the comment: ${src.split("0.32em").length - 2}`],
  ["L12306 fitWhy: 'at the 12 px floor'",
    () => has("On the phone-width dialog's chart, at the 12 px") && ev("DIALOG_FONT_PX_MIN") !== 12,
    () => `DIALOG_FONT_PX_MIN=${ev("DIALOG_FONT_PX_MIN")}`],
  ["L11296 now marker: label takes `--primary-text-color`",
    () => has("so the label needs a theme token rather") && /class="now-label"[^`]*fill="var\(--hpo-ink/.test(src),
    () => "now-label fill=var(--hpo-ink, ...)"],
  ["L11386 estimated label: 'this label uses it too' (--primary-text-color)",
    () => has("on the card in every theme (16.10:1 light, 13.03:1 dark -- see the") && /class="estimated-label"[^`]*fill="var\(--hpo-ink/.test(src),
    () => "estimated-label fill=var(--hpo-ink, ...)"],
  ["L14858 ExpandedDialog: 'its Plan and Setup tabs'",
    () => has("showModal(), its Plan and") && ev(`new ExpandedDialog({}).html({title:"",legend:"",body:"",pill:""}).match(/data-page=/g).length`) > 2,
    () => `tabs drawn: ${ev(`new ExpandedDialog({}).html({title:"",legend:"",body:"",pill:""}).match(/data-page="(\\w+)"/g).join(" ")`)}`],
  ["L14884 activePage: '\"setup\" when chosen, \"plan\" otherwise'",
    () => has(`The page to draw: "setup" when chosen, "plan" otherwise.`) && ev(`(()=>{const d=new ExpandedDialog({});d.page="health";return d.activePage()})()`) === "health",
    () => `activePage() with page=health -> ${ev(`(()=>{const d=new ExpandedDialog({});d.page="health";return d.activePage()})()`)}`],
  ["L18016 LayoutEditor header split by the tidy-up block",
    () => { const h = lineOf("// ---- LayoutEditor ----"); const c = lineOf("class LayoutEditor {"); return h >= 0 && c - h > 30 && /^const LAYOUT_W_PIPE/.test(nextCode(h)); },
    () => `header at L${lineOf("// ---- LayoutEditor ----") + 1}, class at L${lineOf("class LayoutEditor {") + 1}; next code: ${nextCode(lineOf("// ---- LayoutEditor ----")).trim()}`],
  ["L19687 'Item 33: the configured system as a picture' docblock",
    () => /_savingsPageHtml\(\)/.test(nextCodeAfterBlock("/** Item 33: the configured system as a picture") || ""),
    () => `documents: ${(nextCodeAfterBlock("/** Item 33: the configured system as a picture") || "").trim()}`],
  ["L20118 duplicate-registration paragraph",
    () => { const i = lineOf("// A custom element name can only be claimed once per page."); const g = lineOf("const previous = customElements.get(CARD_TAG);"); return i >= 0 && !/customElements/.test(nextCode(i)) && g - i > 50; },
    () => `next code: ${nextCode(lineOf("// A custom element name can only be claimed once per page.")).trim()}; guard at L${lineOf("const previous = customElements.get(CARD_TAG);") + 1}`],
  ["L19282 '---- persistence' section header",
    () => /^\s*\/\/ ---- data extraction/.test(lines[lineOf("// ---- persistence ----") + 2] || "") || /^\s*\/\/ ----/.test(nextCode(lineOf("// ---- persistence ----")) ) ,
    () => `next line after header: ${(lines[lineOf("// ---- persistence ----") + 2] || "").trim()}`],
  ["L19384 '---- headline stats' section header",
    () => /^\s*_render\(\)/.test(nextCodeAfterBlock("// ---- headline stats ----") || ""),
    () => `next code: ${(nextCodeAfterBlock("// ---- headline stats ----") || "").trim()}`],
  ["L19852 '---- The layout editor' section header (in the card class)",
    () => /_attachChartEvents/.test(nextCodeAfterBlock("// ---- The layout editor (v3.16.0, issue #40) ----") || ""),
    () => `next code: ${(nextCodeAfterBlock("// ---- The layout editor (v3.16.0, issue #40) ----") || "").trim()}`],
];

// Null control: comment units in the same file whose statement holds, checked the same way.
const nulls = [
  ["L5152 setLanguage: 'de-AT' -> 'de'", () => has(`"de-AT" -> "de"`) && ev(`(setLanguage("de-AT"), ACTIVE_LANG)`) !== "de"],
  ["L5531 SPACE_BLOCKED_OPACITY dims house traces", () => !/SPACE_BLOCKED_OPACITY/.test(src.slice(src.indexOf("spaceBlocked && s.key"), src.indexOf("spaceBlocked && s.key") + 200))],
  ["L5601 TIME_LABEL_STEPS divide 24", () => ev("TIME_LABEL_STEPS.some(s => 24 % s !== 0)")],
  ["L10415 ACTION_HEATING_MODES excludes off/idle", () => ev(`ACTION_HEATING_MODES.has("off") || ACTION_HEATING_MODES.has("idle")`)],
];

let n = 0;
for (const [name, test, detail] of arms) {
  let hit = false;
  try { hit = !!test(); } catch (e) { hit = false; }
  if (hit) { n++; log(`FALSE ${name} :: ${detail()}`); }
}
let nn = 0;
for (const [name, test] of nulls) { let hit = false; try { hit = !!test(); } catch (e) { hit = true; } if (hit) { nn++; log(`NULL-CONTRADICTED ${name}`); } }
ev(`setLanguage("en")`);
log(`RESULT c1_false_units=${n}`);
log(`RESULT null_contradicted=${nn}`);
