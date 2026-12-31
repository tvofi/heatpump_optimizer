// D4-s1-01. Metric: rows on the Setup page whose drawn name or value is not its whole string, for three household configs, in the view a reader
// first gets (folds closed) and unfolded; twins = rows whose drawn text equals another row's though the slot differs; recourse = cut rows whose click opens a picker holding the uncut name.
// Run: see vlib.mjs env; node $HOME/verify-D4-1/v01_setup_rows.mjs
import { chromium, LANGS, mount, states, PLAN, py, say, tail } from "./vlib.mjs";
const topo = py(`
base={}
dhw={c.CONF_DHW_ENABLED:True}
full=dict(dhw)
for k,v in {'CONF_TWO_ZONE_ENABLED':True,'CONF_WOOD_TANK_VOLUME':500,'CONF_BUFFER_TANK_VOLUME':750,'CONF_WOOD_FURNACE_ENABLED':True}.items():
    if hasattr(c,k): full[getattr(c,k)]=v
print(json.dumps({n:{l:t.describe_setup(cf,l) for l in ${JSON.stringify(LANGS)}} for n,cf in {'empty':base,'dhw':dhw,'full':full}.items()}))`);
const b = await chromium.launch(), page = await b.newPage({ viewport: { width: 1280, height: 1100 } });
const T = {}, add = (k, n) => (T[k] = (T[k] || 0) + n);
for (const cfg of ["empty", "dhw", "full"]) for (const lang of LANGS) {
  const st = states(); st[PLAN()].attributes.setup_topology = topo[cfg][lang];
  await mount(page, { st, lang, view: "setup" });
  const r = await page.evaluate(async () => {
    const R = card.shadowRoot, q = (s) => [...R.querySelectorAll("dialog " + s)];
    const rows = () => q("text.setup-slot").map((t) => t.textContent.replace(/\s+/g, " ").trim());
    const closed = rows(); let presses = 0;
    for (; presses < 40; presses++) { const f = q(".setup-fold-hit").find((e) => e.getAttribute("aria-expanded") !== "true"); if (!f) break; f.dispatchEvent(new MouseEvent("click", { bubbles: true, composed: true })); await new Promise((k) => setTimeout(k, 5)); }
    const open = rows(), cut = open.filter((x) => x.includes("…"));
    const twins = cut.filter((x, i) => cut.indexOf(x) !== i || cut.lastIndexOf(x) !== i);
    // recourse: press each unset row's hit, read the picker's text
    const hits = q("rect.setup-hit[data-key]").filter((h) => !h.classList.contains("setup-fold-hit")).map((h) => h.dataset.key); let picker = 0, tried = 0;
    for (const k of hits.slice(0, 6)) { const h = q(`rect.setup-hit[data-key="${k}"]`)[0]; if (!h) continue; tried++; const full = (h.getAttribute("aria-label") || h.textContent || ""); h.dispatchEvent(new MouseEvent("click", { bubbles: true, composed: true })); await new Promise((ok) => setTimeout(ok, 5)); const p = R.querySelector(".setup-picker"); if (p && p.textContent.includes(full.split(/ [–—-] /)[0].trim())) picker++; if (tried === 1) window.__eg = [full.slice(0, 80), p && p.textContent.replace(/\s+/g, " ").slice(0, 80)]; }
    return { closed: closed.length, closedCut: closed.filter((x) => x.includes("…")).length, open: open.length, cut: cut.length, twins, picker, tried, presses, eg: window.__eg };
  });
  console.log(`  ${cfg} ${lang}: closed ${r.closedCut}/${r.closed} open ${r.cut}/${r.open} folds=${r.presses} twins=${JSON.stringify(r.twins)} picker ${r.picker}/${r.tried} ${lang === "de" ? JSON.stringify(r.eg) : ""}`);
  add(cfg + "_closed_cut", r.closedCut); add(cfg + "_closed_rows", r.closed); add(cfg + "_open_cut", r.cut); add(cfg + "_open_rows", r.open); add(cfg + "_twins", r.twins.length); add("picker_whole", r.picker); add("picker_tried", r.tried);
}
await b.close(); for (const [k, v] of Object.entries(T)) say(k, v); tail();
