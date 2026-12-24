import fs from "fs";
import { load } from "./h_cardload.mjs";
const { context } = await load(process.argv[2]);
const topo = JSON.parse(fs.readFileSync(0, "utf8"));
const E = context.__get("LayoutEditor");
const ss = topo.catalog.find((e) => e.key === "slab_shunt");
if (!ss) { console.log("no slab_shunt in catalog"); process.exit(0); }
const ed = Object.create(E.prototype);
Object.defineProperty(ed, "host", { value: { plan: { attrRaw: () => topo }, _hass: null, config: {} }, writable: true });
ed.edit = { edges: [...ss.edges, ["buffer_tank", "lower_zone"]].filter((e, i, a) => !(e[0] === "buffer_tank" && e[1] === "upper_zone")) };
ed.evaluate();
console.log("draw slab_shunt plus one extra pipe -> " + ed.edit.verdict);
