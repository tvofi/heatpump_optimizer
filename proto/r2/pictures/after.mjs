// node after.mjs -- MOCK-UPS: config 3_two_tanks rendered as render.mjs does, its SVG rewritten in the page.
// Writes after/*.png and sheet.png next to this file.
// Mechanism copied from tests/card_browser.mjs processMatrix.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { planStates, setupSensorStates, DEFAULT_SPACE, HOUR } from "TREE/tests/card_rig.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const repo = "TREE";
const here = path.dirname(new URL(import.meta.url).pathname);
const cfgFile = path.join(here, "configs.json");
const out = path.join(here, "after");
const env = { ...process.env, PYTHONDONTWRITEBYTECODE: "1" };
const planPath = path.join(here, "plan.json");
if (!existsSync(planPath)) {
  execFileSync("python3", ["tests/plan_view.py"], { cwd: repo, stdio: "ignore",
    env: { ...env, PYTHONPATH: "tests/hastub", TMPDIR: here, HPO_PLANDATA: planPath } });
}
const plan = JSON.parse(readFileSync(planPath, "utf8"));
const rows = JSON.parse(readFileSync(cfgFile, "utf8")).filter((r) => r.name === "3_two_tanks");
const topos = JSON.parse(execFileSync("python3", ["-c",
  "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];"
  + "from heatpump_optimizer.topology import describe_setup;"
  + "print(json.dumps([describe_setup(r['config']) for r in json.loads(sys.argv[1])]))",
  JSON.stringify(rows)], { cwd: repo, env, encoding: "utf8", maxBuffer: 64 << 20 }));

// HA's default light theme tokens, as in card_browser.mjs.
const THEME = `--primary-color:#03a9f4;--accent-color:#ff9800;--primary-text-color:#212121;--secondary-text-color:#727272;
  --text-primary-color:#ffffff;--disabled-text-color:#bdbdbd;--primary-background-color:#fafafa;--secondary-background-color:#e5e5e5;
  --card-background-color:#ffffff;--divider-color:rgba(0,0,0,.12);--error-color:#db4437;--warning-color:#ffa600;--success-color:#43a047;--info-color:#039be5;`;

// Runs in the page. v: { layered, wood, inner }.
function mockup(v) {
  const svg = window.__card.shadowRoot.querySelector(".pv-svg");
  const HOT = "rgb(197, 85, 147)", LOW = "rgb(141, 104, 208)", MIX = "rgb(189, 88, 156)", SUP = "rgb(156, 98, 199)";
  for (const p of ["dhw_tank", "buffer_tank"]) svg.querySelector(`[data-part="${p}"]`).remove();
  for (const n of [9, 10, 11, 12, 13, 14]) svg.querySelector(`[data-seg="s${n}"]`).remove();
  svg.querySelectorAll(".pv-terminal").forEach((e) => e.remove());
  for (const t of svg.querySelectorAll("text")) if (["to taps", "cold in"].includes(t.textContent)) t.remove();

  // The B-return arrow sits where the new hot-water return crosses: move it clear.
  svg.querySelector('[data-seg="s4"] .pv-chevron').setAttribute("transform", "translate(345 238.5) rotate(180)");

  // The taps pipe runs where "AB" / "Smart write" sat: drop the latter and give AB its place.
  const valve = [...svg.querySelectorAll('[data-part="mixing_valve"] text')];
  valve.find((t) => t.textContent === "Smart write").remove();
  valve.find((t) => t.textContent === "AB").setAttribute("y", "128");
  if (!v.inner) { // "A" moves under its port, clear of the "heating" caption.
    const portA = valve.find((t) => t.textContent === "A");
    portA.setAttribute("x", "100"); portA.setAttribute("y", "174");
  }

  // One pipe in the card's own segment markup. o: side, still, cls, color, bridge, chevrons [[x,y,deg]].
  const pipe = (d, o) => {
    const still = o.still ? " still" : "", w = o.side === "supply" ? 6 : 5;
    const k = o.still ? w : w - 0.5;
    return `<g class="pv-seg" data-side="${o.side}">`
      + (o.bridge ? `<path class="pv-bridge" d="${o.bridge}"/>` : "")
      + `<path class="pv-casing${still}" d="${d}" stroke-width="${k}"/>`
      + (o.still ? `<path class="pv-core" d="${d}" stroke-width="${w - 2}"/>` : "")
      + `<path class="pv-pipe pv-side-${o.side}${o.cls || ""}${still}" d="${d}"${o.color ? ` style="stroke:${o.color}"` : ""}/>`
      + (o.still ? "" : `<path class="pv-dots" d="${d}" style="animation:none"/>`)
      + (o.chevrons || []).map(([x, y, a]) => `<path class="pv-chevron" transform="translate(${x} ${y}) rotate(${a})" d="M-4 -4 L4 0 L-4 4 Z"/>`).join("")
      + "</g>";
  };
  const text = (cls, x, y, s, anchor = "middle") =>
    `<text class="${cls}" x="${x}" y="${y}" text-anchor="${anchor}" dominant-baseline="central">${s}</text>`;

  // Vessel: y 82..204. x 145..270 in pictures 1-3 (room for the tap-water path), 165..270 in tank in tank.
  const wide = !v.inner, TOP = 82, BOT = 204, MID = 143;
  const L = wide ? 145 : 165, W = 270 - L, C = L + W / 2, TX = wide ? 225 : 204;
  const shape = `M${L} 92 A${W / 2} 10 0 0 1 270 92 V194 A${W / 2} 10 0 0 1 ${L} 194 Z`;
  const at = (y) => `${((y - TOP) / (BOT - TOP)) * 100}%`;
  const stops = v.layered
    ? [[at(MID - 3), HOT], [at(MID + 3), LOW]]
    : [["0%", MIX], ["100%", MIX]];
  svg.querySelector("defs").insertAdjacentHTML("beforeend",
    `<clipPath id="pv-clip-combi"><path d="${shape}"/></clipPath>`
    + `<linearGradient id="pv-grad-combi" gradientUnits="userSpaceOnUse" x1="0" y1="${TOP}" x2="0" y2="${BOT}">`
    + stops.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join("") + "</linearGradient>");

  // Heating feed, lower outlet, hot-water charge and return (still). The wide vessel moves the feed's tee left.
  if (wide) {
    svg.querySelector('.pv-junction[cx="152"]').setAttribute("cx", "137");
    // s1 ends and s3 starts at the tee: move that joint too, or its round caps show.
    svg.querySelectorAll('[data-seg="s1"] path, [data-seg="s3"] path').forEach((e) => e.setAttribute("d", e.getAttribute("d").replace(/([ML])152 57/, "$1137 57")));
    svg.querySelector('[data-part="pump_space"] .pv-title').setAttribute("y", "113");
  }
  const up = wide ? 128 : 130, back = wide ? 138 : 144;
  let pipes = pipe(wide ? "M137 57 L137 146 Q137 154 145 154" : "M152 57 L152 144 Q152 152 160 152 L165 152",
      { side: "supply", still: true, color: LOW })
    + pipe("M218 204 L218 219.5", { side: "return", still: true, color: LOW })
    + pipe(`M354 322.7 L404 322.7 Q412 322.7 412 314.7 L412 ${up + 8} Q412 ${up} 404 ${up} L270 ${up}`,
      { side: "supply", still: true, color: SUP, bridge: `M412 230.5 V246.5 M412 211.5 V227.5 M291.33 ${up} H307.33` })
    + pipe(`M270 ${back} L277 ${back} Q285 ${back} 285 ${back + 8} L285 249.5 Q285 257.5 277 257.5 L218 257.5`,
      { side: "return", still: true, bridge: "M285 230.5 V246.5 M285 211.5 V227.5" });

  // Potable water. In the tank-in-tank picture both run on through the outer wall to the inner vessel.
  const cold = v.inner
    ? "M38 460.5 L124 460.5 Q132 460.5 132 452.5 L132 194 Q132 186 140 186 L210 186 Q218 186 218 178 L218 174"
    : "M38 460.5 L128 460.5 Q136 460.5 136 452.5 L136 199 Q136 191 144 191 L145 191";
  const tapStart = v.inner ? "M218 104 L218 102 Q218 94 210 94" : "M145 94";
  let potable = pipe(cold, { side: "potable", still: true, cls: " pv-mains", bridge: `M${wide ? 136 : 132} 230.5 V246.5` })
    + pipe(`${tapStart} L24 94`, { side: "potable", still: true, color: HOT,
      bridge: (wide ? "M129 94 H144" : "M144 94 H160") + " M98 94 H114 M74 94 H90" });

  let wood = "", boiler = "";
  if (v.wood) {
    wood = pipe("M92 312 L116 312 Q124 312 124 304 L124 174 Q124 166 132 166 L145 166",
      { side: "supply", color: HOT, bridge: "M124 230.5 V246.5", chevrons: [[124, 275, -90]] })
      + pipe("M145 178 L118 178 Q110 178 110 186 L110 332 Q110 340 102 340 L92 340",
        { side: "return", bridge: "M116 178 H132 M110 230.5 V246.5 M110 304 V320", chevrons: [[110, 275, 90]] });
    boiler = `<g class="pv-part"><rect class="pv-eq" data-on="" x="28" y="300" width="64" height="60" rx="8"/>`
      + `<path class="pv-pump on" transform="translate(60 330)" d="M0 -17 C3 -8 12 -6 12 3 A12 12 0 0 1 -12 3 C-12 -3 -8 -6 -6 -9 C-5 -5 -3 -4 -1 -3 C-3 -8 -2 -13 0 -17 Z"/>`
      + text("pv-title", 60, 373, "Wood boiler") + text("pv-cap pv-tone-ok", 60, 389, "burning") + "</g>";
  }

  const rect = (cls, extra) => `<rect class="${cls}" x="${L}" y="${TOP}" width="${W}" height="${BOT - TOP}" clip-path="url(#pv-clip-combi)" ${extra}/>`;
  const bar = (y, h, c) => `<rect class="pv-sight-level" x="260" y="${y}" width="6" height="${h}" rx="2" style="fill:${c}"/>`;
  const probe = (y) => `<circle class="pv-probe" cx="${L}" cy="${y}" r="2.5"/>`;
  let vessel = `<g class="pv-part">` + rect("pv-vessel-fill", "") + rect("pv-vessel-tint", `style="fill:url(#pv-grad-combi)"`)
    + rect("pv-vessel-shade", `fill="url(#pv-shade)"`) + `<path class="pv-eq pv-hollow" d="${shape}"/>`
    + `<rect class="pv-sight-track" x="260" y="92" width="6" height="102" rx="2"/>`
    + `<path class="pv-line" d="${wide ? "M177.5 202.8 v4 M237.5 202.8 v4" : "M192 202.6 v4 M243 202.6 v4"}"/>` + text("pv-title", C, 70, "Combi tank");
  if (v.layered) {
    vessel += `<path d="M${L} ${MID} H270" style="stroke:var(--hpo-ink-2);stroke-width:1;stroke-dasharray:4 3;fill:none"/>`
      + bar(92, MID - 92.5, HOT) + bar(MID + 0.5, 194 - MID - 0.5, LOW)
      + text("pv-hero", TX, 105, "47 °C") + text("pv-cap", TX, 123, "hot water")
      + text("pv-hero", TX, 165, "26.5 °C") + text("pv-cap", TX, 182, "heating")
      + probe(112) + probe(172)
      // Which zone each pipe feeds, named outside the vessel.
      + text("pv-cap", 355, 140, "hot water") + `<g transform="translate(128 121) rotate(-90)">${text("pv-cap", 0, 0, "heating")}</g>`;
  } else {
    vessel += bar(92, 102, MIX) + probe(130);
  }
  // Tap-water path, on top of every vessel layer: in from the cold pipe, along the bottom, up a serpentine
  // (7 turns, x 149..189), out into the "to taps" pipe. Inline style, so no card class dims it.
  if (wide) {
    const step = (196 - 94) / 7, rr = step / 2, x0 = 156, x1 = 182;
    let d = `M143 191 L145 191 C150 191 150 196 ${x0} 196 L${x1} 196`;
    for (let i = 1; i <= 7; i++) {
      const y = 196 - i * step, right = i % 2 === 1;
      d += ` A${rr} ${rr} 0 0 ${right ? 0 : 1} ${right ? x1 : x0} ${y} L${i === 7 ? 143 : right ? x0 : x1} ${y}`;
    }
    svg.querySelector("defs").insertAdjacentHTML("beforeend",
      `<linearGradient id="pv-grad-tap" gradientUnits="userSpaceOnUse" x1="0" y1="196" x2="0" y2="94">`
      + `<stop offset="0" stop-color="rgb(2, 106, 168)"/><stop offset="1" stop-color="${HOT}"/></linearGradient>`);
    vessel += `<path d="${d}" style="fill:none;stroke:url(#pv-grad-tap);stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round;opacity:1"/>`;
  }
  if (!v.layered && !v.inner) vessel += text("pv-hero", TX, 143, "44 °C");
  let inner = "";
  if (v.inner) {
    const s = "M180 112 A38 8 0 0 1 256 112 V166 A38 8 0 0 1 180 166 Z";
    inner = `<path class="pv-vessel-fill" d="${s}"/><path d="${s}" style="fill:${MIX};opacity:0.12"/><path class="pv-eq pv-hollow" d="${s}"/>`
      + text("pv-hero", 218, 126, "44 °C") + text("pv-cap", 218, 146, "hot water") + text("pv-cap", 218, 161, "inside");
  }
  vessel += "</g>";

  const terminals = `<circle class="pv-terminal" cx="38" cy="460.5" r="4"/><circle class="pv-terminal" cx="24" cy="94" r="4"/>`
    + text("pv-cap", 24, 80, "to taps") + `<text class="pv-cap" x="30" y="479.5">cold in</text>`;
  // Pipes go under the parts and junction dots, as in the card; the inner tank and its two pipes go over the outer wall.
  const first = svg.querySelector(".pv-junction");
  first.insertAdjacentHTML("beforebegin", pipes + (v.inner ? "" : potable) + wood);
  svg.insertAdjacentHTML("beforeend", boiler + vessel + (v.inner ? inner + potable : "") + terminals);
  // Butt caps, so the tank-in-tank pipes stop on the inner outline; the far ends sit under the terminals.
  if (v.inner) svg.querySelectorAll('[data-side="potable"] path:not(.pv-bridge)').forEach((e) => { e.style.strokeLinecap = "butt"; });
}

const NOTE = `<div style="font-weight:400;font-size:18px;color:#555">Mock-ups drawn on the released card's own symbols, not the build</div>`;
const VARIANTS = [
  ["1_layered", { layered: true }],
  ["2_layered_wood", { layered: true, wood: true }],
  ["3_no_clear_difference", {}],
  ["4_tank_in_tank", { inner: true }],
];
const SHEET = [
  ["Today: combi, coil", "before/1_combi_coil.png"], ["Today: two tanks", "before/3_two_tanks.png"],
  ["Mock-up: layered", "after/1_layered.png"], ["Mock-up: layered with a wood boiler", "after/2_layered_wood.png"],
  ["Mock-up: no clear difference", "after/3_no_clear_difference.png"], ["Mock-up: tank in tank", "after/4_tank_in_tank.png"],
];

mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
try {
  for (const [name, variant] of VARIANTS) {
    const [i, row] = [0, rows[0]];
    const ctx = await browser.newContext({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2,
      colorScheme: "light", reducedMotion: "reduce" });
    await ctx.clock.setFixedTime(Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR);
    const page = await ctx.newPage();
    page.on("pageerror", (e) => { console.error(String(e)); process.exitCode = 1; });
    await page.goto("about:blank");
    await page.addScriptTag({ path: path.join(repo, "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js") });
    const states = { ...planStates(plan), ...setupSensorStates(), ...row.states };
    states[DEFAULT_SPACE].attributes = { ...states[DEFAULT_SPACE].attributes,
      setup_topology: topos[i], dhw_heating_active: false, dhw_setpoint: 55 };
    await page.evaluate(([theme, st]) => {
      const style = document.createElement("style");
      style.textContent = `html{${theme};background:var(--primary-background-color)}`
        + `body{margin:0;font-family:"Liberation Sans",Arial,sans-serif;color:var(--primary-text-color)}`
        + `heatpump-optimizer-card{display:block}`;
      document.head.appendChild(style);
      const card = document.createElement("heatpump-optimizer-card");
      document.body.appendChild(card);
      card.setConfig({ type: "custom:heatpump-optimizer-card" });
      card.hass = { states: st, language: "en", themes: { darkMode: false } };
      card._onCardClick({});
      card.dialog.page = "setup";
      card.setupView = "process";
      card._render();
      window.__card = card;
    }, [THEME, states]);
    await page.waitForTimeout(200);
    await page.evaluate(mockup, variant);
    await page.locator("heatpump-optimizer-card .pv-svg").screenshot({ path: path.join(out, `${name}.png`) });
    await ctx.close();
  }
  const page = await browser.newPage({ viewport: { width: 1800, height: 800 } });
  await page.setContent(`<body style="margin:0;padding:12px;background:#fff;font:600 24px 'Liberation Sans',Arial,sans-serif;color:#212121;`
    + `display:grid;grid-template-columns:1fr 1fr;gap:16px 12px">`
    + SHEET.map(([label, file]) => `<figure style="margin:0;border:1px solid #ddd;padding:8px"><figcaption>${label}${label.startsWith("Mock-up") ? NOTE : ""}</figcaption>`
      + `<img style="width:100%;display:block" src="data:image/png;base64,${readFileSync(path.join(here, file)).toString("base64")}"></figure>`).join("")
    + "</body>");
  await page.screenshot({ path: path.join(here, "sheet.png"), fullPage: true });
} finally {
  await browser.close();
}
