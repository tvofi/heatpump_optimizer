import fs from "fs"; import path from "path";
const { makeCardContext, loadCard, buildCard, collect, CARD_PATH, DEFAULT_SPACE, DEFAULT_DHW } = await import(path.resolve("tests/card_rig.mjs"));
const cells = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const src = fs.readFileSync(CARD_PATH, "utf8");
for (const [name, topo] of Object.entries(cells)) {
  const { ctx } = makeCardContext(); const Card = loadCard(ctx, src);
  const states = { [DEFAULT_SPACE]: { state: "1.0", attributes: { setup_topology: topo } }, [DEFAULT_DHW]: { state: "0.0", attributes: {} } };
  const c = buildCard(Card, states); c.hass = { ...c.hass, language: name.split("/")[1] };
  c._onCardClick && c._onCardClick({}); c.dialog.page = "setup"; c._render();
  const page = collect(c.shadowRoot).join("\n").replace(/<[^>]*>/g, " ").replace(/\s+/g, " ");
  const lower = (page.match(/(Lower floor \([^)]*\)|Nedervåning \([^)]*\)|Untergeschoss \([^)]*\))/) || [])[0];
  const loop = (page.match(/(Floor loop return|Golvslingans retur|Fußbodenkreis-Rücklauf)/) || [])[0];
  console.log(`CELL ${name}\tlower_box=${lower}\tfloor_loop_slot=${loop}`);
}
