// D12-p2 emitter axis, step 2: the shipped card's setup diagram for each emitter cell.
// Metric (one line): badge_mismatch = zone boxes whose type disc / accessible name says an emitter
// ("radiator" / "slab") other than the one the cell configured for that zone (single zone: the lower answer).
// Count key: the card's rendered <g class="type-badge" data-type=...> and box title, from describe_setup's
// published topology (emitter_topo.py), never the harness's config.
// Command (repo root): node <dir>/emitter_card.mjs <dir>/emitter_topo.json
// Null control: two_zone upper=radiators lower=floor (the shipped default answers) -> 0.
import fs from "fs";
import path from "path";
const RIG = path.resolve("tests/card_rig.mjs");
const { makeCardContext, loadCard, buildCard, collect, CARD_PATH, DEFAULT_SPACE, DEFAULT_DHW, planStates } = await import(RIG);
const cells = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const src = fs.readFileSync(CARD_PATH, "utf8");
const want = { floor: "slab", radiators: "radiator" };
let total = 0;
for (const [name, cell] of Object.entries(cells)) {
  const { ctx } = makeCardContext();
  const Card = loadCard(ctx, src);
  const states = {
    [DEFAULT_SPACE]: { state: "1.0", attributes: { setup_topology: cell.topo } },
    [DEFAULT_DHW]: { state: "0.0", attributes: {} },
  };
  const c = buildCard(Card, states);
  c._onCardClick && c._onCardClick({});
  c.dialog.page = "setup";
  c._render();
  const page = collect(c.shadowRoot).join("\n");
  const groups = page.split("<g>").slice(1).filter((g) => /class="setup-box"/.test(g));
  const rows = [];
  let mism = 0;
  for (const g of groups) {
    const title = (/<text class="setup-title"[^>]*>([^<]*)</.exec(g) || [])[1];
    const type = (/data-type="([a-z_]+)"/.exec(g) || [])[1];
    let zone = null;
    if (title === "House") zone = "lower";       // single zone is modelled from the lower answer
    if (title === "Upper floor") zone = "upper";
    if (title && title.startsWith("Lower floor")) zone = "lower";
    if (!zone) continue;
    const expect = want[cell.emitters[zone]];
    const bad = type !== expect || (/slab/i.test(title) && expect !== "slab");
    if (bad) mism += 1;
    rows.push(`${title}=${type}${bad ? `(configured ${cell.emitters[zone]})` : ""}`);
  }
  total += mism;
  console.log(`CELL ${name}\tbadge_mismatch=${mism}\t${rows.join(", ")}`);
}
console.log(`RESULT badge_mismatch_total=${total}`);
