// What HACS's published README view does to a markdown document (seat D6-s7, part 2).
// Metric: number of the plan's statements about that view which the executed pipeline contradicts.
// Command: HACS=<unpacked hacs-frontend 20250128065759 wheel> HAF=<unpacked home-assistant-frontend 20260128.6 wheel> NODE_LIBS=<dir holding marked 15.0.4 and xss 1.0.15> \
//            node dev/audit/rounds/round13/D6/s7/hacs_pipeline.mjs
//   (pip download hacs-frontend; npm pack marked@15.0.4 xss@1.0.15; xss needs commander and cssfilter beside it)
// Expected: RESULT lines as in REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 CPUs.
// Hooks: README.md of the baseline through the rewriter and whitelist read out of the wheel, not retyped.
// Perturbation: PERTURB=svg renders with allow-svg's whitelist: svg_allowed goes 0 -> 1.
import { readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
const { HACS, HAF, NODE_LIBS, PERTURB } = process.env;
const req = createRequire(join(NODE_LIBS, "x.js"));
const { marked } = req(join(NODE_LIBS, "marked/lib/marked.cjs"));
const { filterXSS, getDefaultWhiteList } = req(join(NODE_LIBS, "xss/lib/index.js"));
const latest = join(HACS, "hacs_frontend/frontend_latest");
const js = readdirSync(latest).filter((f) => f.endsWith(".js"));
const text = (f) => readFileSync(join(latest, f), "utf8");
const dash = text(js.find((f) => text(f).includes("raw.githubusercontent.com")));
const worker = text(js.find((f) => f.startsWith("markdown-worker")));
// the rewriter's span rule and its .md test, taken from the bundle
const rx = dash.match(/\.replace\(\/(\\\[\.\*\?\\\]\\\(\[\^#\]\(\?!\.\*\?:\\\/\\\/\)\.\*\?\\\))\/g/);
if (!rx) throw new Error("the rewriter's regex is not in this bundle");
const SPAN = new RegExp(rx[1], "g");
const isMd = (o) => o.toLowerCase().includes(".md") || o.toLowerCase().includes(".markdown");
const mdRule = dash.includes('toLowerCase().includes(".md")||') && dash.includes('.toLowerCase().includes(".markdown")');
const repo = "tvofi/heatpump_optimizer", ver = "6.3.17";
const rewrite = (s) => s.replace(SPAN, (o) => o.replace("(/", "(").replace("(", `(${isMd(o) ? "https://github.com" : "https://raw.githubusercontent.com"}/${repo}${isMd(o) ? "/blob" : ""}/${ver}/`));
const wl = { ...getDefaultWhiteList(), input: ["type", "disabled", "checked"], "ha-icon": ["icon"] };
if (PERTURB === "svg") Object.assign(wl, { svg: ["xmlns", "height", "width"] });
const render = (s) => filterXSS(marked.parse(rewrite(s), { gfm: true }), { whiteList: wl });
const src = (h) => (h.match(/<img[^>]*?src(?:="([^"]*)")?[^>]*>/) || [, "NOIMG"])[1] || "";
const R = [], check = (id, name, ok, shown) => { R.push(ok); console.log(`${ok ? "holds" : "CONTRADICTED"}\t${id}\t${name}\t${shown}`); };
const readme = readFileSync("README.md", "utf8");
const out = render(readme + "\n\n```mermaid\nflowchart LR\n a-->b\n```\n\n| a | b |\n|---|---|\n| 1 | 2 |\n");
const mk = (dash.match(/<ha-markdown [^>]*additional_info[\s\S]{0,40}/) || [""])[0];
check("92cce8af01", "ha-markdown gets additional_info without allow-svg; whitelist has no svg", mk.includes(".content=") && !/allow-?svg/i.test(mk) && !("svg" in wl), mk.slice(0, 70));
check("b4d8475d49", "a fence is <pre><code> and its language class is gone", /<pre><code>flowchart LR/.test(out) && !out.includes("language-mermaid"), (out.match(/<pre><code[^>]*>flowchart/) || ["none"])[0]);
const haDir = join(HAF, "hass_frontend/frontend_latest"), haWorker = readFileSync(join(haDir, readdirSync(haDir).find((f) => f.startsWith("markdown-worker") && f.endsWith(".js"))), "utf8");
const OWN = /renderer\s*:\s*\{\s*table\(/;
check("d4f098008a", "zero <svg> from README.md, and home-assistant/frontend's worker wraps a table with its own renderer", !/<svg/.test(out) && /<table>/.test(out) && OWN.test(haWorker), `svg=${(out.match(/<svg/g) || []).length} own table renderer: home-assistant/frontend 20260128.6 ${OWN.test(haWorker)}, the copy inside hacs-frontend 20250128065759 ${OWN.test(worker)}`);
check("c6159574cc", "the regex, the first '(' replacement, and the .md test on the whole span", rx[1] === "\\[.*?\\]\\([^#](?!.*?:\\/\\/).*?\\)" && mdRule, rx[1]);
const keep = (v) => src(filterXSS(`<img src="${v}">`, { whiteList: wl }));
check("d2a30be06f", "js-xss keeps absolute, /-, ./- and ../-rooted src and blanks the other relative paths", ["https://a/b.svg", "/b.svg", "./b.svg", "../b.svg"].every((v) => keep(v) === v) && ["b.svg", "docs/b.svg"].every((v) => keep(v) === ""), `bare fragment '#a' -> '${keep("#a")}'`);
check("389090c33a", "a reference image: relative blank, absolute renders", src(render("![m][r]\n\n[r]: docs/img/a.svg\n")) === "" && src(render("![m][r]\n\n[r]: https://x.y/a.svg\n")) === "https://x.y/a.svg", "");
const a1 = src(render("![Module map — see docs/architecture.md](docs/img/arch.svg)")), a2 = src(render("![Module map — see docs/architecture](docs/img/arch.svg)"));
check("d6ffcfe495", "an alt naming a .md file goes to github.com/.../blob, without it to raw", a1.startsWith("https://github.com/") && a1.includes("/blob/") && a2.startsWith("https://raw.githubusercontent.com/"), `${a1} ${a2}`);
const b1 = src(render("![one line](docs/img/a.svg)")), b2 = src(render("![wrapped\nalt](docs/img/a.svg)")), b3 = src(render('<img src="docs/img/a.svg">'));
check("ed1f34b622", "one-line image survives on raw; wrapped alt and HTML relative src are blank", b1.startsWith("https://raw.") && b2 === "" && b3 === "", `'${b1}' '${b2}' '${b3}'`);
const badge = (t) => `[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](${t})`;
const rel = render(badge("LICENSE")), abs = render(badge("https://github.com/x/y/blob/main/LICENSE"));
check("ecd030ad01", "the badge with an absolute target renders", src(abs) === "https://img.shields.io/badge/License-MIT-green.svg", src(abs));
check("29b1d78a52", "a relative target leaves <a> with no href", /<a>|<a href>/.test(rel) && !/<a href="/.test(rel), rel.trim());
console.log(`badge src with a relative target: ${src(rel)}`);
console.log(`RESULT contradicted=${R.filter((x) => !x).length} statements\nRESULT statements=${R.length} statements\nRESULT svg_allowed=${"svg" in wl ? 1 : 0} tags\nRESULT thread_factor=1.00`);
