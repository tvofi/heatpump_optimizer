/* vedpanna-card — wood boiler + accumulator tanks, in the netdash visual language.
 * One card renders the whole Vedpanna view: status, KPI tiles, a live system schematic
 * (modelled on the Heat Pump Optimizer's setup page), charge rings, advice and 48 h charts.
 * All entity values pass through esc(); nothing from states is inserted as raw HTML.
 */
const VP_VERSION = "4.1.1";

// This dashboard's own helper package (packages/vedpanna.yaml): burn detection and stored heat.
// Everything else is resolved from the optimizer at runtime, never named here.
const DEFAULTS = {
  wood_kwh: "sensor.example_13",
  buf_kwh: "sensor.example_3",
  tot_kwh: "sensor.example_4",
  tot_pct: "sensor.example_2",
  burning: "binary_sensor.example_0",
  rise: "sensor.example_14",
  near_full: "binary_sensor.example_1",
  lit: "sensor.example_12",
  out: "sensor.example_11",
};
// The optimizer's own entities, found by integration and translation key in the entity registry.
const OPT_PLATFORM = "heatpump_optimizer";
const OPT_KEYS = {
  dhw_state: "dhw_temperature", // attributes: dhw_heating_active (A/B valve on B), dhw_setpoint
  wood_cheaper: "wood_cheaper",
  advisor: "wood_burn_advisor",
  ext_heat: "external_heat_source",
  price: "cost_current_electricity_price", // the price the optimizer plans with
  topology: "plan_space_heating",
};
const HP_MODES = { heating: "Värme", heat: "Värme", cooling: "Kyla", cool: "Kyla", auto: "Auto", hot_water: "Varmvatten",
  "hot water": "Varmvatten", dhw: "Varmvatten", "heating + hot water": "Värme + varmvatten", off: "Av" };
const TANK_KWH = 47.97;
// Optimizer config slot -> card key. The optimizer publishes its setup (edges between places,
// the sensor in every slot, tank volumes, emitter types) as attribute `setup_topology`; the card
// reads it so the picture and the data follow the optimizer's own Setup page.
const SLOT_MAP = {
  wood_tank_top_entity: "top", wood_tank_bottom_entity: "bottom", buffer_tank_temp_entity: "buffer",
  dhw_temp_entity: "dhw", valve_outlet_temp_entity: "valve", heat_pump_power_entity: "hp_power",
  heat_pump_switch_entity: "hp_switch", heat_pump_mode_entity: "hp_mode", heat_pump_defrost_entity: "hp_defrost",
  heat_pump_online_entity: "hp_online", heat_pump_fault_entity: "hp_fault", outdoor_temp_entity: "outdoor",
  indoor_temp_entity: "indoor", lower_floor_temp_entity: "slab",
  // Optional roles the optimizer has config keys for. Adopted the moment they appear in
  // setup_topology.slots (or set them under `entities:` in the card config).
  heat_pump_supply_temp_entity: "hp_supply", heat_pump_return_temp_entity: "hp_return",
  heat_pump_thermal_power_entity: "hp_heat", heat_pump_duty_entity: "hp_duty",
  flow_meter_entity: "hp_flow", house_flow_meter_entity: "house_flow",
  house_return_temp_entity: "house_return", floor_return_temp_entity: "floor_return",
  space_circulation_pump_entity: "house_pump", vvc_pump_entity: "vvc_pump",
  mixing_valve_write_entity: "valve_cmd", mixing_valve_target_entity: "valve_target",
  mixing_valve_position_entity: "valve_pos", external_heat_entity: "stove",
};
// Slot keys not listed above are still adopted by role, so a future optimizer slot works unchanged.
const SLOT_PATTERNS = [
  [/valve.*position|position.*valve/, "valve_pos"], [/house.*flow|space.*flow/, "house_flow"],
  [/flow_meter|hp.*flow|heat_pump.*flow/, "hp_flow"], [/house.*return/, "house_return"],
  [/(space|circulation).*pump/, "house_pump"], [/duty/, "hp_duty"],
];
const CP = 4.186; // kJ/(kg·K)
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const kwhCap = (litres, maxT) => (litres * 4.186 * (maxT - 30)) / 3600; // one 750 L tank between 30 and 85 °C
const BURN = { win: 60, on: 5, off: 1, hold: 15 }; // same rule as binary_sensor.example_0

// ---- helpers ---------------------------------------------------------------
const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const num = (v, d = NaN) => {
  const n = Number(v);
  return Number.isFinite(n) ? n : d;
};
const fmtN = (v, dec = 0) =>
  Number.isFinite(num(v)) ? num(v).toLocaleString("sv-SE", { minimumFractionDigits: dec, maximumFractionDigits: dec }) : "–";
const hhmm = (t) => new Date(t).toLocaleTimeString("sv-SE", { hour: "2-digit", minute: "2-digit" });
const dayLabel = (t) => {
  const d = new Date(t);
  const today = new Date();
  const y = new Date(Date.now() - 86400000);
  if (d.toDateString() === today.toDateString()) return "i dag";
  if (d.toDateString() === y.toDateString()) return "i går";
  return d.toLocaleDateString("sv-SE", { weekday: "short", day: "numeric", month: "short" });
};
const agoText = (ms) => {
  const m = Math.max(0, Math.round(ms / 60000));
  if (m < 60) return `${Math.max(1, m)} min`;
  const h = Math.floor(m / 60);
  return h < 36 ? `${h} h${m % 60 && h < 6 ? ` ${m % 60} min` : ""}` : `${Math.round(h / 24)} dygn`;
};

// Temperature → colour: one warm hue, lightness carries the value (dark mode: brighter = hotter).
const TEMP_STOPS = {
  dark: [[20, [61, 65, 72]], [35, [104, 82, 66]], [50, [166, 90, 47]], [65, [231, 102, 36]], [82, [255, 166, 92]]],
  light: [[20, [214, 218, 223]], [35, [236, 196, 168]], [50, [240, 150, 96]], [65, [226, 96, 34]], [82, [170, 58, 8]]],
};
function tempColor(t, light) {
  const st = TEMP_STOPS[light ? "light" : "dark"];
  if (!Number.isFinite(t)) return light ? "#c8ccd2" : "#3a3e45";
  if (t <= st[0][0]) return `rgb(${st[0][1].join(",")})`;
  for (let i = 1; i < st.length; i++) {
    if (t <= st[i][0]) {
      const [t0, c0] = st[i - 1];
      const [t1, c1] = st[i];
      const f = (t - t0) / (t1 - t0);
      return `rgb(${c0.map((c, k) => Math.round(c + (c1[k] - c) * f)).join(",")})`;
    }
  }
  return `rgb(${st[st.length - 1][1].join(",")})`;
}

const ICONS = {
  flame: "M12 3c.6 3.2 4.5 5.2 4.5 9.6A4.5 4.5 0 0 1 12 17.1a4.5 4.5 0 0 1-4.5-4.5c0-2 1.1-3.3 2.2-4.4.3 1.4 1 2.4 2 2.8C11.5 8.4 11.3 5.6 12 3zM7 21h10",
  hp: "M4 6h16v12H4zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 9v6M9 12h6M17 8.5h1.5",
  radiator: "M6 6v12M10 6v12M14 6v12M18 6v12M4 9h16M4 15h16",
  floor: "M3 17h18M5 17c1.2-2 2.4-2 3.6 0s2.4 2 3.6 0 2.4-2 3.6 0 2.4 2 3.6 0M3 9l9-5 9 5",
  drop: "M12 3.5c3 4 5.5 7 5.5 10a5.5 5.5 0 0 1-11 0c0-3 2.5-6 5.5-10z",
  valve: "M5 7l7 5-7 5zM19 7l-7 5 7 5zM12 12V5M9.5 5h5",
  out: "M12 3v2M12 19v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M3 12h2M19 12h2M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z",
  check: "M5 12.5l4.2 4.2L19 7.5",
  warn: "M12 4l9 16H3zM12 10v4.5M12 17.6v.1",
  clock: "M12 7v5l3 2M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z",
  coin: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM9.5 9.5c.4-1 1.4-1.5 2.5-1.5 1.5 0 2.5.8 2.5 2s-1 1.6-2.5 2-2.5.8-2.5 2 1 2 2.5 2c1.1 0 2.1-.5 2.5-1.5M12 6.5v1.5M12 16v1.5",
  moon: "M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z",
  arrow: "M5 12h14M13 6l6 6-6 6",
};
const icon = (name, cls = "") => `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[name]}"/></svg>`;

// ---- styles ----------------------------------------------------------------
const STYLE = `
:host{display:block;
  --nd-surface:#17191d;--nd-surface-2:#1e2126;--nd-surface-3:#262a30;--nd-border:rgba(255,255,255,.075);
  --nd-text:#eceef1;--nd-text-2:#a3aab4;--nd-text-3:#6f7782;--nd-grid:rgba(255,255,255,.06);
  --nd-accent:#338ced;--nd-track:rgba(255,255,255,.08);
  --c-a:#e76624;--c-b:#338ced;--c-c:#00a888;--fire:#ff8a3d;
  --s-good:#0aac23;--s-warn:#fbb315;--s-serious:#f18a59;--s-crit:#dc3c3d;
  --nd-font:var(--ha-font-family-body, Roboto, "Inter", system-ui, -apple-system, sans-serif);
  color:var(--nd-text);font-family:var(--nd-font);-webkit-font-smoothing:antialiased}
:host([light]){--nd-surface:#ffffff;--nd-surface-2:#f4f5f7;--nd-surface-3:#eceef1;--nd-border:rgba(0,0,0,.08);
  --nd-text:#191919;--nd-text-2:#5c636d;--nd-text-3:#8b929b;--nd-grid:rgba(0,0,0,.07);--nd-accent:#257de0;--nd-track:rgba(0,0,0,.08);
  --c-a:#f47230;--c-b:#257de0;--c-c:#00a888;--fire:#e0561a}
*{box-sizing:border-box}
.vp{max-width:1600px;margin:0 auto;padding:4px 4px 28px;display:grid;gap:16px;grid-template-columns:repeat(12,minmax(0,1fr))}
.c{grid-column:span 12;background:var(--nd-surface);border:1px solid var(--nd-border);border-radius:18px;padding:18px 20px;min-width:0;position:relative}
:host([size=l]) .sch{grid-column:span 8} :host([size=l]) .side{grid-column:span 4}
:host([size=l]) .half,:host([size=m]) .half{grid-column:span 6} :host([size=m]) .side{grid-column:span 12}
.side{display:flex;flex-direction:column;gap:16px;min-width:0;grid-column:span 12}
:host([size=m]) .side{display:grid;grid-template-columns:1fr 1fr}
.side .c{grid-column:auto}
.ic{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2.1;stroke-linecap:round;stroke-linejoin:round;flex:none}
/* header */
.hdr{grid-column:span 12;display:flex;align-items:center;gap:14px 18px;flex-wrap:wrap;padding:6px 4px 0}
.hdr h1{font-size:26px;font-weight:650;letter-spacing:-.01em;margin:0}
.hdr .sub{color:var(--nd-text-2);font-size:13px;margin-top:3px}
.pill{display:inline-flex;align-items:center;gap:8px;border-radius:999px;padding:7px 14px 7px 10px;font-size:13.5px;font-weight:560;line-height:1}
.pill .ic{width:17px;height:17px}
.pill.ok{background:color-mix(in srgb,var(--s-good) 16%,transparent);color:color-mix(in srgb,var(--s-good) 70%,var(--nd-text))}
.pill.warn{background:color-mix(in srgb,var(--s-warn) 18%,transparent);color:color-mix(in srgb,var(--s-warn) 65%,var(--nd-text))}
.pill.idle{background:var(--nd-surface-2);color:var(--nd-text-2)}
.pill.fire{background:color-mix(in srgb,var(--fire) 20%,transparent);color:color-mix(in srgb,var(--fire) 75%,var(--nd-text))}
.pill.fire .ic{animation:flick 1.6s ease-in-out infinite}
@keyframes flick{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.12) translateY(-1px);opacity:.85}}
.last{margin-left:auto;color:var(--nd-text-2);font-size:13px;display:flex;align-items:center;gap:7px;text-align:right}
.last b{color:var(--nd-text);font-weight:600}
/* KPI tiles */
.kpis{grid-column:span 12;display:grid;gap:12px;grid-template-columns:repeat(6,minmax(0,1fr))}
:host([size=m]) .kpis{grid-template-columns:repeat(3,minmax(0,1fr))} :host([size=s]) .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
.kpi{all:unset;cursor:pointer;background:var(--nd-surface);border:1px solid var(--nd-border);border-radius:16px;padding:14px 16px 8px;min-width:0;display:flex;flex-direction:column}
.kpi:focus-visible,.nd-hit:focus-visible{outline:2px solid var(--nd-accent);outline-offset:2px}
.kpi .k{font-size:12.5px;color:var(--nd-text-2);display:flex;align-items:center;gap:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi .v{font-size:25px;font-weight:650;letter-spacing:-.01em;margin-top:6px;font-variant-numeric:tabular-nums;white-space:nowrap}
.kpi .v small{font-size:13px;font-weight:500;color:var(--nd-text-2);margin-left:3px}
.kpi .s{font-size:12px;color:var(--nd-text-3);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi .spark{height:34px;margin-top:6px}
.kpi .sd{width:8px;height:8px;border-radius:50%;flex:none}
/* card head */
.chd{display:flex;align-items:center;gap:10px;margin-bottom:14px;min-height:28px;flex-wrap:wrap}
.ct{font-size:15.5px;font-weight:620;letter-spacing:.005em}
.cs{color:var(--nd-text-3);font-size:12.5px}
.chd .r{margin-left:auto}
/* schematic */
.schem svg{width:100%;height:auto;display:block;overflow:visible}
.schem text{font-family:var(--nd-font);fill:var(--nd-text);font-variant-numeric:tabular-nums}
.schem .t2{fill:var(--nd-text-2)} .schem .t3{fill:var(--nd-text-3)}
.schem .box{fill:var(--nd-surface-2);stroke:var(--nd-border);stroke-width:1}
.schem .nd-hit{cursor:pointer}
.schem .nd-hit:hover .box{stroke:var(--nd-text-3)}
.schem .pipe{fill:none;stroke-width:6;stroke-linecap:round;stroke-linejoin:round}
.schem .pipe.ret{stroke-width:3.5;opacity:.75}
.schem .flow{fill:none;stroke:rgba(255,255,255,.55);stroke-width:2.2;stroke-linecap:round;stroke-dasharray:2 14;animation:flow 1.4s linear infinite}
:host([light]) .schem .flow{stroke:rgba(255,255,255,.9)}
.schem .flow.ret{stroke-width:1.6;opacity:.6}
@keyframes flow{to{stroke-dashoffset:-16}}
.schem .tank{stroke:var(--nd-border);stroke-width:1.2}
.schem .probe{stroke:var(--nd-text);stroke-width:2}
.schem .glow{animation:glow 1.8s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.35}50%{opacity:.8}}
.schem .ok{fill:var(--s-good)} .schem .warnf{fill:var(--s-warn)}
.legendbar{display:flex;align-items:center;gap:10px;font-size:12px;color:var(--nd-text-3);margin-top:10px;flex-wrap:wrap}
.legendbar .grad{width:160px;height:8px;border-radius:4px}
.legendbar .fl{display:inline-flex;align-items:center;gap:6px}
.legendbar .fl i{width:22px;height:4px;border-radius:2px;background:repeating-linear-gradient(90deg,var(--nd-text-2) 0 3px,transparent 3px 9px)}
/* layout */
:host([size=l]) .third{grid-column:span 4} :host([size=m]) .third{grid-column:span 6} :host([size=m]) .third:last-child{grid-column:span 12}
/* annunciator */
.anns{grid-column:span 12;display:grid;gap:10px;grid-template-columns:repeat(7,minmax(0,1fr))}
:host([size=m]) .anns{grid-template-columns:repeat(4,minmax(0,1fr))} :host([size=s]) .anns{grid-template-columns:repeat(2,minmax(0,1fr))}
.ann{all:unset;cursor:pointer;display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;column-gap:10px;align-items:center;background:var(--nd-surface);border:1px solid var(--nd-border);border-radius:12px;padding:10px 12px;min-width:0}
.ann:focus-visible{outline:2px solid var(--nd-accent);outline-offset:2px}
.ann .lamp{grid-row:span 2;width:12px;height:12px;border-radius:50%;background:var(--nd-track);box-shadow:inset 0 0 0 1px rgba(0,0,0,.25)}
.ann .lamp.run{background:var(--s-good);box-shadow:0 0 10px color-mix(in srgb,var(--s-good) 70%,transparent)}
.ann .lamp.fire{background:var(--fire);box-shadow:0 0 12px var(--fire);animation:flick 1.6s ease-in-out infinite}
.ann .lamp.warn{background:var(--s-warn);box-shadow:0 0 10px color-mix(in srgb,var(--s-warn) 60%,transparent)}
.ann .lamp.info{background:var(--nd-accent)}
.ann .al{font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--nd-text-3)}
.ann .av{font-size:15px;font-weight:620;font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* process mimic */
.mimic{--m-arrow:rgba(255,255,255,.35);--m-arrow-on:#fff;padding-bottom:12px}
:host([light]) .mimic{--m-arrow:rgba(0,0,0,.25);--m-arrow-on:#111}
.mwrap{overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;margin:0 -8px;padding:0 8px;scrollbar-width:thin}
.mwrap svg{display:block;width:100%;min-width:900px;height:auto}
.swipe{display:none;text-align:center;font-size:12px;color:var(--nd-text-3);margin-top:6px}
:host([size=s]) .swipe{display:block}
.mimic text{font-family:var(--nd-font);font-variant-numeric:tabular-nums}
.mimic .eq{font-size:12px;font-weight:650;letter-spacing:.07em;text-transform:uppercase;fill:var(--nd-text-2)}
.mimic .tl{font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;fill:var(--nd-text-3)}
.mimic .tl.hot{fill:var(--fire)}
.mimic .tv{font-size:15px;font-weight:650;fill:var(--nd-text);font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
.mimic .tv.hot{fill:color-mix(in srgb,var(--fire) 80%,var(--nd-text))}
.mimic .tagbg{fill:var(--nd-surface-3);stroke:var(--nd-border)}
.mimic .hit{cursor:pointer}
.mimic .hit:hover .tagbg,.mimic .hit:hover .shell,.mimic .hit:hover .body{stroke:var(--nd-text-3)}
.mimic .hit:focus-visible{outline:none}.mimic .hit:focus-visible .tagbg,.mimic .hit:focus-visible .shell{stroke:var(--nd-accent);stroke-width:2}
.mimic .big{font-size:26px;font-weight:700;fill:#fff;paint-order:stroke;stroke:rgba(0,0,0,.35);stroke-width:3px}
.mimic .mid{font-size:14px;font-weight:650;fill:#fff;paint-order:stroke;stroke:rgba(0,0,0,.35);stroke-width:3px}
.mimic .sub{font-size:11px;fill:rgba(255,255,255,.78);paint-order:stroke;stroke:rgba(0,0,0,.3);stroke-width:2.5px}
:host([light]) .mimic .big,:host([light]) .mimic .mid{fill:#1d1d1d;stroke:rgba(255,255,255,.6)}
:host([light]) .mimic .sub{fill:#3d3d3d;stroke:rgba(255,255,255,.5)}
.mimic .shell{stroke:var(--nd-text-3);stroke-width:1.6}
.mimic .seam{stroke:rgba(0,0,0,.18);stroke-width:1.2}
.mimic .probe{fill:var(--nd-surface);stroke:var(--nd-text);stroke-width:2}
.mimic .lvl{fill:var(--nd-track)}
.mimic .coil{stroke:rgba(255,255,255,.55);stroke-width:3;stroke-linecap:round}
:host([light]) .mimic .coil{stroke:rgba(0,0,0,.35)}
.mimic .metal{fill:#6b7380;stroke:rgba(0,0,0,.3)}
:host([light]) .mimic .metal{fill:#9aa1ab}
.mimic .body{fill:#2c3138;stroke:#454c56;stroke-width:1.5}
:host([light]) .mimic .body{fill:#dfe3e8;stroke:#b3bac3}
.mimic .door{fill:#363c44;stroke:#4d5560;stroke-width:1.2}
:host([light]) .mimic .door{fill:#cfd4da;stroke:#aab1ba}
.mimic .firebox{fill:#111316}
.mimic .fireglow{fill:var(--fire);opacity:.28;animation:glow 1.8s ease-in-out infinite}
.mimic .flames path{transform-box:fill-box;transform-origin:50% 100%}
.mimic .f1{fill:#ff7a1a;animation:fl 1.1s ease-in-out infinite}.mimic .f2{fill:#ffb347;animation:fl 0.9s ease-in-out infinite reverse}.mimic .f3{fill:#ffd36b;animation:fl 1.3s ease-in-out infinite}
@keyframes fl{0%,100%{transform:scaleY(1) skewX(0)}50%{transform:scaleY(1.18) skewX(4deg)}}
.mimic .embers circle{fill:#5a2b14}
.mimic .smoke circle{fill:var(--nd-text-3);opacity:.25;animation:smoke 3s ease-out infinite}
.mimic .smoke circle:nth-child(2){animation-delay:1s}.mimic .smoke circle:nth-child(3){animation-delay:2s}
@keyframes smoke{0%{opacity:0;transform:translateY(8px)}30%{opacity:.3}100%{opacity:0;transform:translateY(-18px)}}
.mimic .pbody{fill:var(--nd-surface-3);stroke:var(--nd-text-3);stroke-width:1.6}
.mimic .ptri{fill:var(--nd-text-3)}
.mimic .pump.run .pbody{fill:color-mix(in srgb,var(--s-good) 30%,var(--nd-surface-3));stroke:var(--s-good)}
.mimic .pump.run .ptri{fill:var(--s-good)}
.mimic .pring{fill:none;stroke:var(--s-good);stroke-width:2;stroke-dasharray:4 5;transform-box:fill-box;transform-origin:center;animation:spin 3s linear infinite}
.mimic .valve{fill:var(--nd-surface-3);stroke:var(--nd-text-2);stroke-width:1.6;stroke-linejoin:round}
.mimic .stem{stroke:var(--nd-text-2);stroke-width:2.4}
.mimic .wheel{fill:none;stroke:var(--nd-text-2);stroke-width:2.4}
.mimic .flange{fill:#8a929d;stroke:rgba(0,0,0,.45);stroke-width:1.5}
.mimic .actuator{fill:var(--nd-surface-3);stroke:var(--nd-text-3);stroke-width:1.4;stroke-dasharray:3 2}
.mimic .act-t{font-size:13px;font-weight:700;fill:var(--nd-text-3)}
.mimic .stem-dot{fill:var(--nd-text-2)}
.mimic .rad{fill:var(--nd-surface-2);stroke:var(--nd-border)}
.mimic .fin{opacity:.9}
.mimic .slab{fill:color-mix(in srgb,var(--nd-text-3) 22%,var(--nd-surface-2));stroke:var(--nd-border)}
.mimic .grille{fill:#1d2126;stroke:#4d5560;stroke-width:2}
:host([light]) .mimic .grille{fill:#c4cad1;stroke:#9aa1ab}
.mimic .blade{fill:#7d8693}
.mimic .fan.spin{animation:spin 1.2s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.mimic .lcd{fill:#0d1a12;stroke:#3b4a40}
.mimic .lcdt{font-size:15px;font-weight:700;fill:#5df08a;font-family:ui-monospace,Menlo,monospace}
.mimic .led{fill:#3a3f46}.mimic .led.on{fill:var(--s-good)}.mimic .led.warn{fill:var(--s-warn)}
.mimic .tap{stroke:#8a929d;stroke-width:5;stroke-linecap:round}
.mimic .drip{fill:var(--c-b)}
.mimic .mflow{fill:none;stroke:rgba(255,255,255,.7);stroke-width:2;stroke-linecap:round;stroke-dasharray:3 13;animation:flow 1.2s linear infinite}
:host([light]) .mimic .mflow{stroke:rgba(255,255,255,.95)}
.legendbar.r{margin:0 0 0 auto}
.flows{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;align-items:stretch}
.fchip{display:flex;flex-direction:column;gap:2px;background:var(--nd-surface-2);border:1px solid var(--nd-border);border-radius:10px;padding:7px 10px;min-width:0}
.fchip .fl2{font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--nd-text-3)}
.fchip b{font-size:13.5px;font-weight:620;font-variant-numeric:tabular-nums}
.fchip i{font-style:normal;font-size:11.5px;color:var(--nd-text-3)}
.fnote{align-self:center;margin-left:auto;font-size:11.5px;color:var(--nd-text-3)}
@media (prefers-reduced-motion: reduce){.mimic .mflow,.mimic .fan.spin,.mimic .pring,.mimic .flames path,.mimic .fireglow,.mimic .smoke circle,.ann .lamp.fire{animation:none!important}}
/* rings */
.rings{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.ring{display:flex;flex-direction:column;align-items:center;min-width:0}
.ring svg{width:100%;max-width:118px;height:auto}
.ring .rv{font-size:21px;font-weight:650;fill:var(--nd-text);font-family:var(--nd-font);font-variant-numeric:tabular-nums}
.ring .ru{font-size:11px;fill:var(--nd-text-2);font-family:var(--nd-font)}
.ring .rl{font-size:12.5px;color:var(--nd-text-2);margin-top:-8px;text-align:center}
.ring .rl b{color:var(--nd-text);font-weight:600}
.est{margin-top:12px;padding:10px 12px;border-radius:12px;background:var(--nd-surface-2);font-size:13px;color:var(--nd-text-2);display:flex;gap:8px;align-items:center}
.est b{color:var(--nd-text)}
/* advice */
.adv{display:flex;flex-direction:column;gap:10px}
.ar{display:flex;gap:10px;align-items:flex-start;font-size:13.5px;color:var(--nd-text-2);line-height:1.35}
.ar .ib{width:30px;height:30px;border-radius:9px;display:grid;place-items:center;background:var(--nd-surface-2);flex:none;color:var(--nd-text-2)}
.ar .ib.on{color:var(--fire);background:color-mix(in srgb,var(--fire) 16%,transparent)}
.ar .ib.good{color:var(--s-good);background:color-mix(in srgb,var(--s-good) 14%,transparent)}
.ar b{color:var(--nd-text);font-weight:600}
/* charts */
.lg{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12.5px;color:var(--nd-text-2);margin:-4px 0 10px}
.lg span{display:inline-flex;align-items:center;gap:7px}
.lg i{width:12px;height:3px;border-radius:2px}
.lg i.band{width:12px;height:10px;border-radius:2px;background:color-mix(in srgb,var(--fire) 22%,transparent)}
.lg b{color:var(--nd-text);font-weight:600;font-variant-numeric:tabular-nums}
.chart{position:relative;height:var(--h,210px);touch-action:pan-y}
.chart svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.chart text{font-family:var(--nd-font);font-size:11px;fill:var(--nd-text-3);font-variant-numeric:tabular-nums}
.chart .gl{stroke:var(--nd-grid);stroke-width:1}
.chart .ln{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.chart .xh{stroke:var(--nd-text-3);stroke-width:1;stroke-dasharray:2 3}
.chart .hd{stroke:var(--nd-surface);stroke-width:2}
.chart .band{fill:color-mix(in srgb,var(--fire) 13%,transparent)}
.chart .bandt{fill:color-mix(in srgb,var(--fire) 75%,var(--nd-text-2));font-size:10.5px}
.tip{position:absolute;pointer-events:none;background:var(--nd-surface-3);border:1px solid var(--nd-border);border-radius:10px;padding:8px 10px;font-size:12px;box-shadow:0 6px 20px rgba(0,0,0,.35);opacity:0;transition:opacity .1s;white-space:nowrap;z-index:2;font-variant-numeric:tabular-nums}
.tip .tt{color:var(--nd-text-3);font-size:11px;margin-bottom:4px}
.tip .tr{display:flex;align-items:center;gap:7px;margin-top:2px}
.tip .tr i{width:9px;height:3px;border-radius:2px}
.tip .tr b{margin-left:auto;padding-left:14px;font-weight:600}
.tip .fire{color:color-mix(in srgb,var(--fire) 80%,var(--nd-text));margin-top:4px;font-size:11.5px}
.empty{padding:30px;text-align:center;color:var(--nd-text-2)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
@media (prefers-reduced-motion: reduce){.schem .flow,.schem .glow,.pill.fire .ic{animation:none!important}}
`;

// ---- schematic geometry (two layouts) ---------------------------------------
const LAYOUTS = {
  wide: {
    vb: [1000, 470],
    boiler: { x: 20, y: 50, w: 190, h: 150 },
    dhw: { x: 20, y: 290, w: 190, h: 120 },
    wood: { x: 285, y: 46, w: 116, h: 300 },
    buf: { x: 470, y: 46, w: 116, h: 300 },
    hp: { x: 438, y: 384, w: 180, h: 80 },
    valve: { x: 650, y: 120, w: 160, h: 104 },
    up: { x: 845, y: 30, w: 145, h: 116 },
    down: { x: 845, y: 196, w: 145, h: 116 },
    pipes: {
      boilerSup: [[210, 92], [285, 92]],
      boilerRet: [[285, 170], [210, 170]],
      coupleTop: [[401, 80], [470, 80]],
      coupleBot: [[470, 318], [401, 318]],
      hpSup: [[498, 384], [498, 346]],
      hpRet: [[558, 346], [558, 384]],
      feedWood: [[343, 46], [343, 22], [630, 22]],
      feedBuf: [[528, 46], [528, 22]],
      feed: [[630, 22], [630, 172], [650, 172]],
      ret: [[730, 224], [730, 300], [586, 300]],
      toUp: [[810, 172], [826, 172], [826, 88], [845, 88]],
      toDown: [[826, 172], [826, 254], [845, 254]],
      coil: [[285, 300], [248, 300], [248, 350], [210, 350]],
    },
  },
  tall: {
    vb: [420, 700],
    boiler: { x: 10, y: 10, w: 195, h: 104 },
    hp: { x: 215, y: 10, w: 195, h: 104 },
    wood: { x: 45, y: 156, w: 120, h: 220 },
    buf: { x: 255, y: 156, w: 120, h: 220 },
    dhw: { x: 10, y: 418, w: 195, h: 96 },
    valve: { x: 215, y: 418, w: 195, h: 96 },
    up: { x: 10, y: 574, w: 195, h: 110 },
    down: { x: 215, y: 574, w: 195, h: 110 },
    pipes: {
      boilerSup: [[80, 114], [80, 156]],
      boilerRet: [[130, 156], [130, 114]],
      coupleTop: [[165, 186], [255, 186]],
      coupleBot: [[255, 350], [165, 350]],
      hpSup: [[290, 114], [290, 156]],
      hpRet: [[340, 156], [340, 114]],
      feedWood: [],
      feedBuf: [],
      feed: [[210, 186], [210, 398], [312, 398], [312, 418]],
      ret: [],
      toUp: [[312, 514], [312, 544], [107, 544], [107, 574]],
      toDown: [[312, 544], [312, 574]],
      coil: [[105, 376], [105, 418]],
    },
  },
};

class VedpannaCard extends HTMLElement {
  setConfig(config) {
    this._userEntities = { ...((config && config.entities) || {}) };
    this._fallback = { ...((config && config.fallback_entities) || {}) };
    this._config = { ...config, entities: { ...DEFAULTS, ...this._fallback, ...this._userEntities } };
    this._topoSig = null;
    this._charts = {};
  }

  getCardSize() {
    return 24;
  }

  getGridOptions() {
    return { columns: "full" };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (!this.shadowRoot) this._setup();
    const light = hass.themes && hass.themes.darkMode === false;
    this.toggleAttribute("light", !!light);
    this._applyTopology(hass);
    const E = this._config.entities;
    const key = [...Object.values(E).map((e) => hass.states[e]?.state), hass.states[E.dhw_state]?.attributes?.dhw_heating_active, this._topoSig, light].join("|");
    if (key !== this._lastKey) {
      this._lastKey = key;
      this._render();
    }
    if (first || !this._histAt || Date.now() - this._histAt > 300000) this._loadHistory();
  }

  _optEntities(hass) {
    const out = {};
    const reg = hass.entities || {};
    for (const [id, e] of Object.entries(reg)) {
      if (e.platform !== OPT_PLATFORM || !hass.states[id]) continue;
      for (const [role, tk] of Object.entries(OPT_KEYS)) if (e.translation_key === tk && !out[role]) out[role] = id;
    }
    // Registry not loaded (or a renamed key): fall back to what the states themselves say.
    if (!out.dhw_state) out.dhw_state = Object.keys(hass.states).find((id) => id.startsWith("sensor.") && "dhw_heating_active" in (hass.states[id].attributes || {}));
    if (!out.topology) out.topology = Object.keys(hass.states).find((id) => id.startsWith("sensor.") && hass.states[id].attributes?.setup_topology);
    return out;
  }

  _applyTopology(hass) {
    const opt = this._optEntities(hass);
    const topoId = this._config.topology_entity || opt.topology;
    const topo = topoId && hass.states[topoId]?.attributes?.setup_topology || null;
    const sig = JSON.stringify([opt, topo && [topo.layout, topo.edges, (topo.slots || []).map((x) => [x.key, x.entity]), topo.wood, topo.buffer, topo.zone_emitters]]);
    if (sig === this._topoSig) return;
    this._topoSig = sig;
    this._topoId = topoId;
    this._topo = topo;
    const fromTopo = {};
    for (const slot of (topo && topo.slots) || []) {
      if (!slot.entity) continue;
      const role = SLOT_MAP[slot.key] || (SLOT_PATTERNS.find(([re]) => re.test(slot.key)) || [])[1];
      if (role && !fromTopo[role]) fromTopo[role] = slot.entity;
    }
    const { topology, ...optRoles } = opt;
    // Precedence: card `entities:` > optimizer slots > the optimizer's own entities > fallbacks > helpers.
    this._config.entities = { ...DEFAULTS, ...this._fallback, ...optRoles, ...fromTopo, ...this._userEntities };
    // Which source each role came from, for the flows readout and debugging.
    this._entitySource = Object.fromEntries(Object.keys(this._config.entities).map((k) => [k,
      k in this._userEntities ? "card" : k in fromTopo ? "optimizer" : k in optRoles ? "optimizer" : k in this._fallback ? "fallback" : "package"]));
  }

  _setup() {
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${STYLE}</style><div class="vp" role="region" aria-label="Vedpanna"></div>`;
    this._root = this.shadowRoot.querySelector(".vp");
    const open = (ev) => {
      const el = ev.target.closest && ev.target.closest("[data-more]");
      if (!el) return;
      ev.preventDefault();
      const e = new Event("hass-more-info", { bubbles: true, composed: true });
      e.detail = { entityId: el.dataset.more };
      this.dispatchEvent(e);
    };
    this.shadowRoot.addEventListener("click", open);
    this.shadowRoot.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") open(ev);
    });
  }

  connectedCallback() {
    this._tick = setInterval(() => this._render(), 60000);
    this._ro = new ResizeObserver(() => {
      const w = this.getBoundingClientRect().width;
      const size = w >= 1180 ? "l" : w >= 720 ? "m" : "s";
      if (size !== this.getAttribute("size")) {
        this.setAttribute("size", size);
        this._render();
      } else this._drawCharts();
    });
    this._ro.observe(this);
  }

  disconnectedCallback() {
    clearInterval(this._tick);
    this._ro?.disconnect();
  }

  // ---- state access ------------------------------------------------------------
  _s(k) {
    return this._hass?.states[this._config.entities[k]];
  }
  _v(k) {
    // The hot-water set-point is the optimizer's own (it writes it to the pump), not an entity guess.
    if (k === "dhw_set" && !this._config.entities.dhw_set) return num(this._s("dhw_state")?.attributes?.dhw_setpoint);
    return num(this._s(k)?.state);
  }
  _on(k) {
    return this._s(k)?.state === "on";
  }

  // ---- history -----------------------------------------------------------------
  async _loadHistory() {
    if (!this._hass || this._histLoading) return;
    this._histLoading = true;
    this._histAt = Date.now();
    const E = this._config.entities;
    const end = new Date();
    const ids = [E.top, E.bottom, E.buffer, E.dhw, E.valve, E.outdoor, E.tot_kwh];
    try {
      const [res, week] = await Promise.all([
        this._hass.callWS({ type: "history/history_during_period", start_time: new Date(end - 48 * 3600e3).toISOString(),
          end_time: end.toISOString(), entity_ids: ids, minimal_response: true, no_attributes: true, significant_changes_only: false }),
        this._hass.callWS({ type: "history/history_during_period", start_time: new Date(end - 7 * 86400e3).toISOString(),
          end_time: end.toISOString(), entity_ids: [E.top], minimal_response: true, no_attributes: true, significant_changes_only: false }),
      ]);
      const conv = (arr) => (arr || []).map((x) => [x.lu != null ? x.lu * 1000 : new Date(x.last_updated || x.last_changed).getTime(), num(x.s ?? x.state)])
        .filter((p) => Number.isFinite(p[1]));
      const pts = {};
      for (const [e, arr] of Object.entries(res || {})) pts[e] = conv(arr);
      this._hist = { end: end.getTime(), pts };
      this._burns = this._detectBurns(conv((week || {})[E.top]));
      this._render();
    } catch (e) {
      this._histErr = String(e?.message || e);
    } finally {
      this._histLoading = false;
    }
  }

  /** Same rule as binary_sensor.example_0, run over the history: a burn starts when the
   * upper tank rose >= 5 °C within an hour and ends when the hourly rise stayed < 1 °C for 15 min. */
  _detectBurns(pts) {
    if (pts.length < 2) return [];
    const T = pts.map((p) => p[0]);
    const at = (t) => {
      let lo = 0, hi = T.length - 1;
      if (t < T[0]) return null;
      while (lo < hi) {
        const mid = (lo + hi + 1) >> 1;
        if (T[mid] <= t) lo = mid; else hi = mid - 1;
      }
      return pts[lo][1];
    };
    const W = BURN.win * 60e3;
    const out = [];
    let on = false, start = 0, offSince = 0;
    for (let t = T[0] + W; t <= Date.now(); t += 60e3) {
      const a = at(t - W), b = at(t);
      if (a == null || b == null) continue;
      const rise = b - a;
      if (!on && rise >= BURN.on) {
        on = true;
        start = t - W;
        offSince = 0;
      } else if (on) {
        if (rise < BURN.off) {
          offSince = offSince || t;
          if (t - offSince >= BURN.hold * 60e3) {
            out.push(this._burnInfo(pts, start, offSince));
            on = false;
          }
        } else offSince = 0;
      }
    }
    if (on) out.push(this._burnInfo(pts, start, null));
    return out;
  }

  _burnInfo(pts, s, e) {
    const seg = pts.filter((p) => p[0] >= s && (e == null || p[0] <= e));
    const v0 = pts.filter((p) => p[0] <= s).pop()?.[1] ?? seg[0]?.[1];
    const max = Math.max(...seg.map((p) => p[1]));
    return { start: s, end: e, from: v0, peak: max };
  }

  _series(entity, minutes = 10, hours = 48) {
    const list = this._hist?.pts[entity] || [];
    const n = Math.round((hours * 60) / minutes);
    const t0 = Date.now() - hours * 3600e3;
    const out = [];
    let j = 0, last = null;
    for (let i = 0; i < n; i++) {
      const tb = t0 + (i + 1) * minutes * 60e3;
      let sum = 0, cnt = 0;
      while (j < list.length && list[j][0] <= tb) {
        if (list[j][0] > tb - minutes * 60e3) {
          sum += list[j][1];
          cnt++;
        }
        last = list[j][1];
        j++;
      }
      out.push([tb - (minutes * 60e3) / 2, cnt ? sum / cnt : last]); // sensors report on change: carry forward
    }
    return out;
  }

  // ---- render ------------------------------------------------------------------
  _render() {
    if (!this._root || !this._hass) return;
    if (!this._s("top")) {
      this._root.innerHTML = `<div class="c empty">Väntar på ${esc(this._config.entities.top)} …</div>`;
      return;
    }
    const size = this.getAttribute("size") || "l";
    this._charts = {};
    this._root.innerHTML =
      this._header() + this._annunciator() + this._mimic() +
      this._chartTanks() + this._chartHouse() + this._advice();
    this._drawCharts();
    const wrap = this.shadowRoot.querySelector(".mwrap");
    if (wrap && size === "s" && this._scrollX == null) this._scrollX = 250;   // start on the tanks
    if (wrap && this._scrollX != null) wrap.scrollLeft = this._scrollX;
    if (wrap) wrap.onscroll = () => { this._scrollX = wrap.scrollLeft; };
  }

  _status() {
    const burning = this._on("burning");
    const pct = this._v("tot_pct");
    const ute = this._v("outdoor");
    const wood = this._on("wood_cheaper");
    if (burning) return { cls: "fire", ic: "flame", text: "Det eldas i pannan" };
    if (pct < 15 && (wood || ute < 0)) return { cls: "warn", ic: "flame", text: "Dags att elda" };
    if (pct < 15) return { cls: "idle", ic: "warn", text: "Tankarna är nästan tomma" };
    return { cls: "ok", ic: "check", text: "Värme lagrad i tankarna" };
  }

  _lastBurn() {
    const b = (this._burns || []).slice(-1)[0];
    if (this._on("burning")) {
      const since = b && b.end == null ? b.start : new Date(this._s("lit")?.state).getTime();
      return Number.isFinite(since)
        ? `Tändes <b>${esc(hhmm(since))}</b> · vedtanken ${esc(fmtN(this._v("rise"), 1))} °C senaste timmen`
        : `Vedtanken stiger ${esc(fmtN(this._v("rise"), 1))} °C per timme`;
    }
    if (b && b.end) {
      return `Senast eldat <b>${esc(dayLabel(b.start))} ${esc(hhmm(b.start))}–${esc(hhmm(b.end))}</b> · ${esc(fmtN(b.from))} → ${esc(fmtN(b.peak))} °C · slocknade för ${esc(agoText(Date.now() - b.end))} sedan`;
    }
    const out = new Date(this._s("out")?.state).getTime();
    if (Number.isFinite(out)) return `Senast slocknad för <b>${esc(agoText(Date.now() - out))}</b> sedan`;
    return this._burns ? "Ingen eldning den senaste veckan" : "";
  }

  _header() {
    const st = this._status();
    return `<div class="hdr"><div><h1>Vedpanna</h1><div class="sub">Vedtank + bufferttank via 4-vägsventil · varmvattentank laddad av värmepumpen (växelventil A/B) och förvärmd via spiral i vedtanken</div></div>
      <span class="pill ${st.cls}" role="status">${icon(st.ic)}${esc(st.text)}</span>
      <div class="last">${icon("clock")}<span>${this._lastBurn()}</span></div></div>`;
  }

  _kpis() {
    const tile = (key, label, val, unit, dec, sub, chartKey, color) => {
      this._charts[chartKey] = { spark: true, series: [{ color, pts: this._series(this._config.entities[key], 15, 24) }] };
      return `<button class="kpi" data-more="${esc(this._config.entities[key])}" aria-label="${esc(`${label}: ${fmtN(val, dec)} ${unit}`)}">
        <span class="k"><i class="sd" style="background:${color}"></i>${esc(label)}</span>
        <span class="v">${esc(fmtN(val, dec))}<small>${esc(unit)}</small></span><span class="s">${sub}</span>
        <div class="spark chart" data-chart="${chartKey}"></div></button>`;
    };
    const light = this.hasAttribute("light");
    const tc = (k) => tempColor(this._v(k), light);
    const pct = this._v("tot_pct");
    return `<div class="kpis">
      ${tile("tot_kwh", "Lagrad värme", this._v("tot_kwh"), "kWh", 1, `${esc(fmtN(pct))} % av ~96 kWh`, "k_tot", "var(--c-a)")}
      ${tile("top", "Vedtank övre", this._v("top"), "°C", 1, `nedre ${esc(fmtN(this._v("bottom"), 1))} °C`, "k_top", tc("top"))}
      ${tile("buffer", "Bufferttank", this._v("buffer"), "°C", 1, "nedre givare", "k_buf", tc("buffer"))}
      ${tile("dhw", "Varmvatten", this._v("dhw"), "°C", 1, "via spiral i vedtanken", "k_dhw", tc("dhw"))}
      ${tile("valve", "Framledning", this._v("valve"), "°C", 1, "efter shuntventilen", "k_valve", tc("valve"))}
      ${tile("outdoor", "Ute", this._v("outdoor"), "°C", 1, `inne ${esc(fmtN(this._v("indoor"), 1))} °C`, "k_out", "var(--nd-text-3)")}
    </div>`;
  }

  // ---- schematic -----------------------------------------------------------------
  _schematic(kind) {
    const L = LAYOUTS[kind];
    const light = this.hasAttribute("light");
    const E = this._config.entities;
    const T = (k) => this._v(k);
    const col = (t) => tempColor(t, light);
    const burning = this._on("burning");
    const hpOn = this._v("hp_power") > 0.05 || this._v("hp_heat") > 0.1;
    const nearFull = this._on("near_full");
    const valveOn = Number.isFinite(T("valve")) && Number.isFinite(T("indoor")) && T("valve") > T("indoor") + 1;
    const top = T("top"), bot = T("bottom"), buf = T("buffer");
    const path = (pts) => pts.map(([x, y], i) => `${i ? "L" : "M"}${x},${y}`).join("");
    const pipe = (pts, color, { ret = false, active = false, label } = {}) => {
      if (!pts || pts.length < 2) return "";
      const d = path(pts);
      return `<path class="pipe${ret ? " ret" : ""}" d="${d}" stroke="${color}"><title>${esc(label || "")}</title></path>` +
        (active ? `<path class="flow${ret ? " ret" : ""}" d="${d}"/>` : "");
    };
    let svg = "";
    // pipes first (under the boxes)
    const P = L.pipes;
    svg += pipe(P.boilerSup, burning ? col(top) : col(bot), { active: burning, label: "Vedpanna → vedtank" });
    svg += pipe(P.boilerRet, col(bot), { ret: true, active: burning, label: "Retur till vedpannan" });
    svg += pipe(P.coupleTop, col(top), { active: nearFull, label: "Vedtank ↔ bufferttank (parallellkopplade)" });
    svg += pipe(P.coupleBot, col(Math.min(bot, buf)), { ret: true, active: nearFull, label: "Vedtank ↔ bufferttank, nedre" });
    svg += pipe(P.hpSup, col(T("hp_supply")), { active: hpOn, label: "Värmepump → bufferttank" });
    svg += pipe(P.hpRet, col(T("hp_return")), { ret: true, active: hpOn, label: "Retur till värmepumpen" });
    svg += pipe(P.feedWood, col(top), { active: valveOn, label: "Vedtank → shuntventil" });
    svg += pipe(P.feedBuf, col(buf), { active: valveOn, label: "Bufferttank → shuntventil" });
    svg += pipe(P.feed, col(Math.max(num(top, -99), num(buf, -99))), { active: valveOn, label: "Till shuntventilen" });
    svg += pipe(P.ret, col(T("slab")), { ret: true, active: valveOn, label: "Retur från huset" });
    svg += pipe(P.toUp, col(T("valve")), { active: valveOn, label: "Framledning övervåning" });
    svg += pipe(P.toDown, col(T("valve")), { active: valveOn, label: "Framledning nedervåning" });
    svg += pipe(P.coil, col(top), { label: "Varmvattenspiral i vedtanken" });

    // tanks
    const tank = (b, id, name, tTop, tBot, kwh, sub, ent) => {
      const gid = `tg${id}${kind}`;
      const rx = 20;
      const pct = Math.max(0, Math.min(1, num(kwh, 0) / TANK_KWH));
      return `<g class="nd-hit" data-more="${esc(ent)}" tabindex="0" role="button" aria-label="${esc(`${name}: ${Number.isFinite(tTop) ? fmtN(tTop, 1) + " °C upptill, " : ""}${fmtN(tBot, 1)} °C nertill, ${fmtN(kwh, 1)} kWh`)}">
        <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="${col(Number.isFinite(tTop) ? tTop : tBot)}"/><stop offset="1" stop-color="${col(tBot)}"/></linearGradient></defs>
        <rect class="tank" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="${rx}" fill="url(#${gid})"/>
        <rect x="${b.x + b.w - 9}" y="${b.y + 14}" width="4" height="${b.h - 28}" rx="2" fill="rgba(0,0,0,.22)"/>
        <rect x="${b.x + b.w - 9}" y="${b.y + 14 + (b.h - 28) * (1 - pct)}" width="4" height="${(b.h - 28) * pct}" rx="2" fill="rgba(255,255,255,.75)"/>
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + 30}" text-anchor="middle" style="font-size:13px;font-weight:620">${esc(name)}</text>
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + 47}" text-anchor="middle" class="t2" style="font-size:11.5px">750 L</text>
        ${Number.isFinite(tTop) ? `<text x="${b.x + b.w / 2 - 4}" y="${b.y + 86}" text-anchor="middle" style="font-size:22px;font-weight:650">${esc(fmtN(tTop, 1))}°</text>
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + 102}" text-anchor="middle" class="t2" style="font-size:11px">övre</text>` : `<text x="${b.x + b.w / 2 - 4}" y="${b.y + 92}" text-anchor="middle" class="t2" style="font-size:11px">ingen övre givare</text>`}
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + b.h - 44}" text-anchor="middle" style="font-size:${Number.isFinite(tTop) ? 17 : 22}px;font-weight:650">${esc(fmtN(tBot, 1))}°</text>
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + b.h - 29}" text-anchor="middle" class="t2" style="font-size:11px">nedre</text>
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + b.h / 2 + 8}" text-anchor="middle" style="font-size:12.5px;font-weight:600">${esc(fmtN(kwh, 1))} kWh</text>
        <text x="${b.x + b.w / 2 - 4}" y="${b.y + b.h / 2 + 24}" text-anchor="middle" class="t2" style="font-size:11px">${esc(sub)}</text></g>`;
    };
    // boxes
    const box = (b, ic, title, lines, ent, { hot = false, glow = false } = {}) => {
      const rows = lines.map(([k, v], i) => `<text x="${b.x + 14}" y="${b.y + 58 + i * 19}" class="t2" style="font-size:12px">${esc(k)}</text>
          <text x="${b.x + b.w - 14}" y="${b.y + 58 + i * 19}" text-anchor="end" style="font-size:12.5px;font-weight:600">${esc(v)}</text>`).join("");
      return `<g class="nd-hit" ${ent ? `data-more="${esc(ent)}" tabindex="0" role="button"` : ""} aria-label="${esc(title + ": " + lines.map((l) => l.join(" ")).join(", "))}">
        ${glow ? `<rect class="glow" x="${b.x - 4}" y="${b.y - 4}" width="${b.w + 8}" height="${b.h + 8}" rx="18" fill="none" stroke="var(--fire)" stroke-width="3"/>` : ""}
        <rect class="box" x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="14"/>
        <g transform="translate(${b.x + 12},${b.y + 12}) scale(.95)" style="color:${hot ? "var(--fire)" : "var(--nd-text-2)"}">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="${ICONS[ic]}"/></svg></g>
        <text x="${b.x + 42}" y="${b.y + 28}" style="font-size:13.5px;font-weight:620">${esc(title)}</text>${rows}</g>`;
    };
    const rise = T("rise");
    svg += box(L.boiler, "flame", "Vedpanna", [
      ["Status", burning ? "Eldas" : "Släckt"],
      ["Ändring 1 h", `${rise > 0 ? "+" : ""}${fmtN(rise, 1)} °C`],
      ...(L.boiler.h > 120 ? [["Senast tänd", this._burns?.length ? `${dayLabel(this._burns.slice(-1)[0].start)} ${hhmm(this._burns.slice(-1)[0].start)}` : "–"]] : []),
    ], E.burning, { hot: burning, glow: burning });
    svg += box(L.hp, "hp", "Värmepump", [
      [this._s("hp_switch")?.state === "off" ? "Av" : (HP_MODES[String(this._s("hp_mode")?.state || "").toLowerCase()] || this._s("hp_mode")?.state || "På"), `${fmtN(this._v("hp_power"), 2)} kW el`],
      ...(L.hp.h > 90 ? [["Fram / retur", `${fmtN(T("hp_supply"), 0)} / ${fmtN(T("hp_return"), 0)} °C`]] : []),
    ], E.hp_power, { hot: hpOn });
    svg += box(L.dhw, "drop", "Varmvatten", [
      ["Temperatur", `${fmtN(T("dhw"), 1)} °C`],
      ...(L.dhw.h > 100 ? [["Laddas", "via spiral i vedtanken"]] : []),
    ], E.dhw);
    svg += box(L.valve, "valve", "Shuntventil", [
      ["Framledning", `${fmtN(T("valve"), 1)} °C`],
      ...(L.valve.h > 100 ? [["Typ", "4-vägs, manuell"]] : []),
    ], E.valve, { hot: valveOn });
    svg += box(L.up, "radiator", "Övervåning", [["Inne", `${fmtN(T("indoor"), 1)} °C`], ...(L.up.h > 100 ? [["Ute", `${fmtN(T("outdoor"), 1)} °C`]] : [])], E.indoor);
    svg += box(L.down, "floor", "Nedervåning", [["Golvvärme", `${fmtN(T("slab"), 1)} °C`], ...(L.down.h > 100 ? [["Typ", "gjuten platta"]] : [])], E.slab);
    svg += tank(L.wood, "w", "Vedtank", top, bot, this._v("wood_kwh"), `${fmtN(this._v("wood_kwh") / TANK_KWH * 100)} % laddad`, E.top);
    svg += tank(L.buf, "b", "Buffert", NaN, buf, this._v("buf_kwh"), "minst, en givare", E.buffer);
    if (nearFull) {
      const [a, b2] = P.coupleTop;
      svg += `<text x="${(a[0] + b2[0]) / 2}" y="${a[1] - 10}" text-anchor="middle" class="t2" style="font-size:11px">delar värme</text>`;
    }
    const [W, H] = L.vb;
    const desc = `Vedpanna ${burning ? "eldas" : "släckt"}; vedtank ${fmtN(top, 1)}/${fmtN(bot, 1)} °C; bufferttank ${fmtN(buf, 1)} °C; värmepump ${hpOn ? "går" : "står"}; framledning ${fmtN(T("valve"), 1)} °C.`;
    const grad = (light ? TEMP_STOPS.light : TEMP_STOPS.dark).map(([t, c], i, a) => `rgb(${c.join(",")}) ${((t - a[0][0]) / (a[a.length - 1][0] - a[0][0])) * 100}%`).join(",");
    return `<div class="chd"><span class="ct">Systemet</span><span class="cs">färg = temperatur · rörelse = flöde · tryck på en del för detaljer</span></div>
      <div class="schem"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(desc)}">${svg}</svg></div>
      <div class="legendbar"><span>${TEMP_STOPS.dark[0][0]} °C</span><span class="grad" style="background:linear-gradient(90deg,${grad})"></span><span>${TEMP_STOPS.dark[TEMP_STOPS.dark.length - 1][0]} °C</span>
        <span class="fl"><i></i>flöde just nu</span></div>`;
  }

  // ---- process HMI -----------------------------------------------------------------
  _annunciator() {
    const { burning, hpOn, houseRun: valveOn } = this._runState();
    const mode = this._s("hp_switch")?.state === "off" ? "Av" : (HP_MODES[String(this._s("hp_mode")?.state || "").toLowerCase()] || this._s("hp_mode")?.state || "På");
    const pct = this._v("tot_pct");
    const item = (lamp, label, value, ent) =>
      `<button class="ann" data-more="${esc(ent)}"><i class="lamp ${lamp}"></i><span class="al">${esc(label)}</span><span class="av">${esc(value)}</span></button>`;
    return `<div class="anns" role="list" aria-label="Driftstatus">
      ${item(burning ? "fire" : "off", "Panna", burning ? "Eldas" : "Släckt", this._config.entities.burning)}
      ${item(burning ? "run" : "off", "Laddpump", burning ? "Går" : "Står", this._config.entities.burning)}
      ${item(hpOn ? "run" : "off", "Värmepump", `${mode} · ${fmtN(this._v("hp_power"), 2)} kW`, this._config.entities.hp_power)}
      ${item(hpOn ? "run" : "off", "Växelventil A/B", this._dhwCharging() ? "B · varmvatten" : "A · buffert", this._config.entities.dhw_state)}
      ${item(valveOn ? "run" : "off", "Shunt · motor offline", `${fmtN(this._v("valve"), 1)} °C fram`, this._config.entities.valve)}
      ${item(pct < 15 ? "warn" : "run", "Lagrat", `${fmtN(this._v("tot_kwh"), 1)} kWh · ${fmtN(pct)} %`, this._config.entities.tot_kwh)}
      ${item("info", "Ute", `${fmtN(this._v("outdoor"), 1)} °C`, this._config.entities.outdoor)}
    </div>`;
  }

  /** What the heat pump serves right now, if an actual-duty sensor is configured (optimizer vocabulary). */
  _duty() {
    const st = this._s("hp_duty");
    if (!st) return null;
    const w = String(st.state).toLowerCase().replace(/[_-]+/g, " ").trim();
    if (["hot water", "dhw", "domestic hot water", "water heating"].includes(w)) return "dhw";
    if (["heating", "space heating", "heat"].includes(w)) return "space";
    if (["defrost", "defrosting"].includes(w)) return "defrost";
    if (["idle", "no request", "standby"].includes(w)) return "idle";
    return null;
  }

  /** A/B on B. A measured duty sensor decides. Otherwise the pump's mode: hot-water-only is B,
   *  heating-only is A. In the combined mode the pump picks itself: B only while the optimizer
   *  asks for hot water AND the outlet runs clearly hotter than both stores (hot-water charging
   *  holds it at 54-61 °C, space heating a few K over the buffer). The optimizer's flag alone is
   *  not evidence: it stays on while the pump serves space heating. */
  _dhwCharging() {
    const d = this._duty();
    if (d) return d === "dhw";
    const mode = String(this._s("hp_mode")?.state || "").toLowerCase();
    const flag = String(this._s("dhw_state")?.attributes?.dhw_heating_active ?? "").toLowerCase() === "true";
    const hotWater = /dhw|hot water|varmvatten/.test(mode);
    const heating = /heat|värme/.test(mode);
    if (hotWater && !heating) return true;
    if (heating && !hotWater) return false;
    if (!flag) return false;
    const out = this._v("hp_supply"), tank = this._v("dhw"), buf = this._v("buffer");
    if (!Number.isFinite(out)) return flag;
    return (!Number.isFinite(tank) || out >= tank + 3) && (!Number.isFinite(buf) || out >= buf + 8);
  }

  _toKgS(st) {
    const v = num(st?.state);
    if (!Number.isFinite(v)) return NaN;
    const u = String(st.attributes?.unit_of_measurement || "L/min").toLowerCase().replace("³", "3");
    if (u.includes("kg/s") || u === "l/s") return v;
    if (u.includes("/min")) return v / 60;
    if (u.includes("m3/h")) return v / 3.6;
    if (u.includes("/h")) return v / 3600;
    return v / 60;
  }

  _runState() {
    const T = (k) => this._v(k);
    const duty = this._duty();
    const stove = this._s("stove");
    const burning = this._on("burning") || (stove ? stove.state === "on" || num(stove.state) > 60 : false);
    let hpOn = T("hp_power") > 0.05 || T("hp_heat") > 0.1, hpSrc = "effekt";
    const hpFlow = this._toKgS(this._s("hp_flow"));
    if (Number.isFinite(hpFlow)) { hpOn = hpFlow > 0.02; hpSrc = "flödesmätare"; }
    if (duty) { hpOn = duty !== "idle"; hpSrc = "driftsignal"; }
    if (this._s("hp_switch")?.state === "off") hpOn = false;
    const pump = this._s("house_pump");
    const houseFlow = this._toKgS(this._s("house_flow"));
    let houseRun = T("valve") > T("indoor") + 1, houseSrc = "framledning > inne";
    if (pump) { houseRun = pump.state === "on" || num(pump.state) > 2; houseSrc = "pumpsignal"; }
    if (Number.isFinite(houseFlow)) { houseRun = houseFlow > 0.01; houseSrc = "flödesmätare"; }
    return { burning, hpOn, hpSrc, duty, houseRun, houseSrc, defrost: this._on("hp_defrost") || duty === "defrost", nearFull: this._on("near_full") };
  }

  /** Mass flows (kg/s) in every drawn segment. Measured where a sensor exists, otherwise from
   * energy balances: heat pump m = Q/(cp·ΔT); house loop constant-speed pump (config or 0.25 kg/s);
   * 4-way share of tank water f = (T_out − T_ret)/(T_tank − T_ret); wood-first between the tanks
   * (the optimizer's two_tank_4way rule); boiler loop from the wood tank's rise rate; tank and
   * bottom-pipe segments from mass conservation at every T. */
  _flowModel(c) {
    const T = (k) => this._v(k);
    const cfg = this._config;
    const src = {};
    // heat pump loop
    let mhp = 0;
    if (c.hpOn) {
      const meter = this._toKgS(this._s("hp_flow"));
      const dt = T("hp_supply") - T("hp_return");
      const q = T("hp_heat");
      if (Number.isFinite(meter)) { mhp = meter; src.hp = "mätt"; }
      else if (Number.isFinite(q) && q > 0 && dt >= 2) { mhp = q / (CP * dt); src.hp = "värme ÷ ΔT"; }
      else if (Number.isFinite(q) && q > 0) { mhp = q / (CP * 5); src.hp = "värme ÷ 5 K (antaget)"; }
      else { mhp = 0.3; src.hp = "antaget"; }
      mhp = clamp(mhp, 0.03, 1.5);
    }
    // house loop
    let mh = 0;
    if (c.houseRun) {
      const meter = this._toKgS(this._s("house_flow"));
      if (Number.isFinite(meter)) { mh = meter; src.house = "mätt"; }
      else { mh = num(cfg.house_flow_kg_s, 0.25); src.house = cfg.house_flow_kg_s ? "inställt" : "antaget 0,25 kg/s"; }
    }
    // return temperature and the valve's tank share
    const Tv = T("valve"), Tin = T("indoor"), Tout = T("outdoor");
    const qHouse = Math.max(0, num(cfg.house_ua_kw_k, 0.12) * (num(Tin, 20) - num(Tout, 0)));
    let Tr = T("house_return"), trSrc = "mätt";
    if (!Number.isFinite(Tr)) { Tr = T("floor_return"); trSrc = "mätt (golvslinga)"; }
    if (!Number.isFinite(Tr)) { Tr = mh > 0 ? Tv - qHouse / (CP * mh) : Tv - 3; trSrc = "beräknad"; }
    src.ret = trSrc;
    const Tw = c.wood ? c.midW : NaN, Tb = c.buf;
    const Tsrc = Math.max(num(Tw, -99), num(Tb, -99));
    let f = 1;
    if (c.valve) {
      const pos = T("valve_pos");
      if (Number.isFinite(pos)) { f = clamp(pos > 1 ? pos / 100 : pos, 0, 1); src.mix = "ventilläge"; }
      else if (Tsrc > Tr + 0.5) { f = clamp((Tv - Tr) / (Tsrc - Tr), 0, 1); src.mix = "energibalans"; }
      else { f = 1; src.mix = "energibalans"; }
    }
    // wood first while usable, buffer for the rest (smooth over 3 K)
    const sw = c.wood && Number.isFinite(Tw) ? clamp((Tw - (num(Tv, 0) + 1)) / 3, 0, 1) : 0;
    const m = { hp: mhp, h: mh, f, sw, tr: Tr };
    m.vw = mh * f * sw;
    m.vb = mh * f * (1 - sw);
    m.ret = mh * (1 - f);
    m.A = c.hpOn && !c.bPos ? mhp : 0;
    m.B = c.hpOn && c.bPos ? mhp : 0;
    // boiler loop: stored-heat rise plus what the valve takes from the wood tank, at ~10 K over the boiler
    if (c.burning && c.wood) {
      const rise = Math.max(0, num(T("rise"), 0));
      const pb = (c.vW * CP * rise) / 3600 + m.vw * CP * Math.max(0, num(Tw, 0) - Tr);
      m.b = clamp(pb / (CP * 10), 0.05, 0.8);
      src.boiler = "laddning ÷ 10 K";
    } else m.b = 0;
    m.x = c.burning && c.nearFull ? 0.5 * m.b : 0; // spill wood → buffer over the top pipe
    // bottom pipe, positive = towards the wood tank (leftwards)
    m.bw = c.wood ? m.vw + m.x : 0;           // up into the wood tank's bottom port
    // mass conservation at each T along the bottom pipe (wood leg carries m.bw)
    m.L3 = m.bw - mh - m.B;                    // 507 → 480 (return + jacket enter at 480)
    m.L2 = m.L3 + m.ret;                       // 570 → 507 (valve draws m.ret at 507)
    m.L1 = m.L2 + mhp;                         // buffer bottom → 570 (heat pump draws at 570)
    m.up = c.twoZone ? mh * num(cfg.upper_share, 0.6) : mh;
    m.low = mh - m.up;
    return { m, src };
  }

  _flowReadout(F, c) {
    const { m, src } = F;
    const fmt = (kg) => `${fmtN(kg, 2)} kg/s · ${fmtN(kg * 60, 0)} l/min`;
    const chip = (label, val, how) => `<span class="fchip"><span class="fl2">${esc(label)}</span><b>${esc(val)}</b>${how ? `<i>${esc(how)}</i>` : ""}</span>`;
    const parts = [];
    parts.push(chip("Värmepumpskrets", c.hpOn ? fmt(m.hp) : "står", c.hpOn ? `${c.bPos ? "B → VV-mantel" : "A → buffert"} · ${src.hp}` : ""));
    parts.push(chip("Huskrets", c.houseRun ? fmt(m.h) : "står", c.houseRun ? src.house : ""));
    if (c.valve && c.houseRun) parts.push(chip("Shunt", `${fmtN(m.f * 100)} % från tankarna`, `${src.mix} · retur ${fmtN(m.tr, 1)} °C (${src.ret})`));
    if (c.wood && c.houseRun && m.f > 0.01) parts.push(chip("Tankuttag", `ved ${fmtN(m.sw * 100)} % · buffert ${fmtN((1 - m.sw) * 100)} %`, "ved först"));
    if (c.wood) parts.push(chip("Laddkrets ved", m.b > 0 ? fmt(m.b) : "står", m.b > 0 ? src.boiler : ""));
    return `<div class="flows" aria-label="Massflöden">${parts.join("")}<span class="fnote">pilarnas fart ∝ massflöde</span></div>`;
  }

  _mimic() {
    const light = this.hasAttribute("light");
    const E = this._config.entities;
    const T = (k) => this._v(k);
    const col = (t) => tempColor(t, light);
    const RS = this._runState();
    const { burning, hpOn, defrost, nearFull } = RS;
    const valveOn = RS.houseRun;
    const top = T("top"), bot = T("bottom"), buf = T("buffer");
    const topo = this._topo || {};
    const edges = new Set((topo.edges || []).map((e) => e.join(">")));
    const known = edges.size > 0;
    const wood = known ? [...edges].some((e) => e.startsWith("wood_tank>")) && topo.wood?.present !== false : true;
    const dhwTank = topo.dhw !== false && (known ? [...edges].some((e) => e.endsWith(">dhw_tank")) : true) && topo.dhw_source !== "combi";
    const coil = wood && dhwTank && (known ? edges.has("wood_tank>dhw_tank") : true);
    const hpDhw = dhwTank && (known ? edges.has("heat_pump>dhw_tank") : true);
    const valve = known ? [...edges].some((e) => e.endsWith(">mixing_valve")) : true;
    const twoZone = topo.two_zone !== false && (known ? edges.has("mixing_valve>lower_zone") || edges.has("buffer_tank>lower_zone") || edges.has("slab_shunt>lower_zone") : true);
    const ze = topo.zone_emitters || { upper_zone: "radiators", lower_zone: "floor" };
    const vW = num(topo.wood?.volume_l, 750), vB = num(topo.buffer?.volume_l, 750), vD = num(this._config.dhw_volume, 150);
    const bufMax = num(topo.buffer?.max_temp, 85);
    const bPos = hpDhw && this._dhwCharging();
    const flowA = hpOn && !bPos, flowB = hpOn && bPos;
    const dhwT = T("dhw");
    const casing = light ? "rgba(0,0,0,.14)" : "rgba(0,0,0,.45)";
    let pipes = "", arrows = "";

    // `flow` is kg/s along the drawn direction (negative = against it); true/false for unknown size.
    const pipe = (pts, color, flow, label, w = 6) => {
      const d = pts.map(([x, y], i) => `${i ? "L" : "M"}${x},${y}`).join("");
      const kg = typeof flow === "number" ? flow : flow ? 0.25 : 0;
      const active = Math.abs(kg) >= 0.01;
      const v = clamp(160 * Math.abs(kg), 7, 150); // px/s, proportional to mass flow
      const tip = `${label}${typeof flow === "number" && active ? ` · ≈ ${fmtN(Math.abs(kg), 2)} kg/s (${fmtN(Math.abs(kg) * 60, 0)} l/min)` : active ? "" : " · inget flöde"}`;
      pipes += `<path d="${d}" fill="none" stroke="${casing}" stroke-width="${w + 4}" stroke-linejoin="round" stroke-linecap="round"/>` +
        `<path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"><title>${esc(tip)}</title></path>` +
        (active ? `<path class="mflow" d="${d}" style="animation-duration:${(16 / v).toFixed(2)}s${kg < 0 ? ";animation-direction:reverse" : ""}"/>` : "");
      if (kg < 0) pts = pts.slice().reverse();
      // direction arrow on the longest segment
      let best = 0, bi = 0;
      for (let i = 1; i < pts.length; i++) {
        const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
        if (L > best) { best = L; bi = i; }
      }
      if (best > 40) {
        const [x0, y0] = pts[bi - 1], [x1, y1] = pts[bi];
        const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, a = (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI;
        arrows += `<path d="M-6,-6 L5,0 L-6,6" transform="translate(${mx},${my}) rotate(${a})" fill="none" stroke="${active ? "var(--m-arrow-on)" : "var(--m-arrow)"}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>`;
      }
    };
    const tag = (x, y, label, value, { w = 112, anchor = "start", hot = false, ent } = {}) => {
      const x0 = anchor === "end" ? x - w : anchor === "middle" ? x - w / 2 : x;
      return `<g class="tag${ent ? " hit" : ""}" ${ent ? `data-more="${esc(ent)}" tabindex="0" role="button"` : ""} aria-label="${esc(label + " " + value)}">
        <rect x="${x0}" y="${y}" width="${w}" height="38" rx="6" class="tagbg"/>
        <text x="${x0 + 9}" y="${y + 14}" class="tl">${esc(label)}</text>
        <text x="${x0 + 9}" y="${y + 31}" class="tv${hot ? " hot" : ""}">${esc(value)}</text></g>`;
    };
    const pump = (x, y, run, label, dir = 0) => `<g class="pump${run ? " run" : ""}" aria-label="${esc(label + (run ? " går" : " står"))}" role="img">
        <circle cx="${x}" cy="${y}" r="15" class="pbody"/>
        ${run ? `<circle cx="${x}" cy="${y}" r="20" class="pring"/>` : ""}
        <path d="M-7,-8 L9,0 L-7,8 Z" transform="translate(${x},${y}) rotate(${dir})" class="ptri"/>
        <text x="${x}" y="${y - 24}" text-anchor="middle" class="tl">${esc(label)}</text></g>`;
    const vessel = (x, y, w, h, id, name, tTop, tBot, kwh, ent, cap = TANK_KWH) => {
      const d = `M${x},${y + 40} Q${x},${y} ${x + w / 2},${y} Q${x + w},${y} ${x + w},${y + 40} V${y + h - 40} Q${x + w},${y + h} ${x + w / 2},${y + h} Q${x},${y + h} ${x},${y + h - 40} Z`;
      const gid = `mv${id}`;
      const pct = Math.max(0, Math.min(1, num(kwh, 0) / cap));
      const outerLeft = id !== "b"; const lx = outerLeft ? x + 10 : x + w - 19, ly0 = y + 52, lh = h - 104; const px = outerLeft ? x + w - 4 : x + 4;
      const hasTop = Number.isFinite(tTop);
      return `<g class="hit" data-more="${esc(ent)}" tabindex="0" role="button" aria-label="${esc(`${name}: ${hasTop ? fmtN(tTop, 1) + " °C upptill, " : ""}${fmtN(tBot, 1)} °C nertill, ${fmtN(kwh, 1)} kWh, ${fmtN(pct * 100)} % laddad`)}">
        <defs><linearGradient id="${gid}" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="${col(hasTop ? tTop : tBot)}"/><stop offset=".55" stop-color="${col(hasTop ? (tTop + tBot) / 2 : tBot)}"/><stop offset="1" stop-color="${col(tBot)}"/></linearGradient>
          <linearGradient id="${gid}s" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient></defs>
        <path d="${d}" fill="url(#${gid})" class="shell"/>
        <path d="${d}" fill="url(#${gid}s)"/>
        <line x1="${x + 8}" x2="${x + w - 8}" y1="${y + 40}" y2="${y + 40}" class="seam"/><line x1="${x + 8}" x2="${x + w - 8}" y1="${y + h - 40}" y2="${y + h - 40}" class="seam"/>
        ${hasTop ? `<text x="${x + w / 2 - 6}" y="${y + 76}" text-anchor="middle" class="big">${esc(fmtN(tTop, 1))}°</text>
        <text x="${x + w / 2 - 6}" y="${y + 92}" text-anchor="middle" class="sub">övre givare</text>` : `<text x="${x + w / 2 - 6}" y="${y + 80}" text-anchor="middle" class="sub">ingen övre givare</text>`}
        <text x="${x + w / 2 - 6}" y="${y + h / 2 - 30}" text-anchor="middle" class="mid">${esc(fmtN(kwh, 1))} kWh</text>
        <text x="${x + w / 2 - 6}" y="${y + h - 66}" text-anchor="middle" class="big">${esc(fmtN(tBot, 1))}°</text>
        <text x="${x + w / 2 - 6}" y="${y + h - 50}" text-anchor="middle" class="sub">nedre givare</text>
        ${hasTop ? `<circle cx="${px}" cy="${y + 66}" r="4" class="probe"/>` : ""}<circle cx="${px}" cy="${y + h - 72}" r="4" class="probe"/>
        <rect x="${lx}" y="${ly0}" width="9" height="${lh}" rx="4.5" class="lvl"/>
        <rect x="${lx}" y="${ly0 + lh * (1 - pct)}" width="9" height="${lh * pct}" rx="4.5" fill="var(--c-a)"/>
        <text x="${lx + 4.5}" y="${ly0 - 8}" text-anchor="middle" class="sub">${esc(fmtN(pct * 100))} %</text>
        <text x="${x + (id === "b" ? 42 : 0)}" y="${y - 12}" class="eq">${esc(name)}</text></g>`;
    };

    // ---- pipes ----
    // Hydraulics (per the owner): wood and buffer tanks in parallel via a top and a bottom pipe;
    // the 4-way valve draws from the middle of each tank and, through a T, from the bottom pipe;
    // heat-pump port A tees into the buffer's middle port; the house return and the jacket return
    // tee into the bottom pipe. Crossings that are NOT junctions get a bridge; junctions get a dot.
    let over = "", front = "";
    const bridge = (x, y, vertical, color, w = 6) => {
      const d = vertical ? `M${x},${y - 13}V${y + 13}` : `M${x - 13},${y}H${x + 13}`;
      over += `<path d="${d}" stroke="var(--nd-surface)" stroke-width="${w + 14}" fill="none"/>` +
        `<path d="${d}" stroke="${casing}" stroke-width="${w + 4}" fill="none"/><path d="${d}" stroke="${color}" stroke-width="${w}" fill="none"/>`;
    };
    const tee = (x, y, color) => { over += `<circle cx="${x}" cy="${y}" r="6" fill="${color}" stroke="${casing}" stroke-width="2"/>`; };
    const midW = Number.isFinite(top) && Number.isFinite(bot) ? (top + bot) / 2 : top;
    const botT = wood ? Math.min(num(bot, 99), num(buf, 99)) : buf;
    const F = this._flowModel({ ...RS, bPos, wood, valve, twoZone, midW, buf, vW });
    const m = F.m;
    this._lastFlows = F;
    if (wood) {
      pipe([[205, 232], [300, 232]], burning ? col(top) : col(bot), m.b, "Vedpanna → vedtank (laddkrets)");
      pipe([[300, 432], [205, 432]], col(bot), m.b, "Vedtank → vedpanna (retur)", 4);
    }
    // Ports on the FRONT of the two large tanks (flanged nozzles on the tank face): top, middle and
    // bottom. Pipes leaving a front port are drawn over the tank, on the `front` layer.
    const frontPipe = (...args) => { const p0 = pipes, a0 = arrows; pipes = ""; arrows = ""; pipe(...args); front += pipes + arrows; pipes = p0; arrows = a0; };
    const flange = (x, y, color) => { front += `<circle cx="${x}" cy="${y}" r="9" class="flange"/><circle cx="${x}" cy="${y}" r="4.5" fill="${color}"/>`; };
    const WX = 438, BX = 592, YT = 150, YM = 316, YB = 492, YU = 96, YL = 548;
    const aCol = col(m.A > 0 ? T("hp_supply") : buf);
    if (wood) {
      // top pipe ⊓ (wood → buffer positive) and the bottom pipe ⊔ in segments between its T's
      frontPipe([[WX, YT], [WX, YU], [BX, YU], [BX, YT]], col(Math.max(num(top, -99), num(buf, -99))), m.x, "Vedtank ↔ bufferttank, övre parallellrör");
      frontPipe([[480, YL], [WX, YL], [WX, YB]], col(botT), m.bw, "Nedre parallellrör → vedtankens bottenport", 4);
      frontPipe([[WX, YM], [489, YM]], col(midW), m.vw, "Vedtank (mittport) → 4-vägsventil");
      flange(WX, YT, col(top)); flange(WX, YM, col(midW)); flange(WX, YB, col(bot));
    }
    frontPipe([[BX, YB], [BX, YL], [570, YL]], col(botT), m.L1, "Bufferttankens bottenport → nedre parallellrör", 4);
    frontPipe([[570, YL], [507, YL]], col(botT), m.L2, "Nedre parallellrör", 4);
    frontPipe([[507, YL], [480, YL]], col(botT), m.L3, "Nedre parallellrör", 4);
    // buffer middle port: A tees in at x 542, the valve draws at 525
    frontPipe([[BX, YM], [542, YM]], aCol, m.vb - m.A, "Bufferttank (mittport) ↔ T (port A)");
    pipe([[542, YM], [valve ? 525 : 507, YM]], col(buf), m.vb, valve ? "T → 4-vägsventil" : "Bufferttank → framledning");
    flange(BX, YM, col(buf)); flange(BX, YB, col(buf));
    if (valve) {
      pipe([[507, YL], [507, 334]], col(botT), m.ret, "Nedre parallellrör → 4-vägsventil (retur/blandning)", 4);
      tee(507, YL, col(botT));
    }
    // supply to the house
    pipe([[507, valve ? 298 : YM], [507, 70], [960, 70]], col(T("valve")), m.h, "Framledning");
    pipe([[960, 70], [960, 98], [990, 98]], col(T("valve")), m.up, "Framledning övervåning");
    if (twoZone) { pipe([[960, 70], [960, 238], [990, 238]], col(T("valve")), m.low, "Framledning nedervåning"); tee(960, 70, col(T("valve"))); }
    if (wood) bridge(507, YU, true, col(T("valve")));
    // returns from the house -> bottom pipe (jacket return tees in at x 992)
    pipe([[1170, 128], [1188, 128], [1188, 640], [992, 640]], col(m.tr), m.up + (twoZone ? m.low : 0), "Retur från huset", 4);
    if (twoZone) { pipe([[1170, 282], [1188, 282]], col(m.tr), m.low, "Retur nedervåning", 4); tee(1188, 282, col(m.tr)); }
    pipe([[992, 640], [480, 640], [480, YL]], col(m.tr), m.h + m.B, "Retur → nedre parallellröret (T)", 4);
    tee(480, YL, col(botT));
    // heat pump -> A/B: A tees into the buffer's middle port, B to the jacket of the hot-water tank
    pipe(hpDhw ? [[810, 480], [810, 458]] : [[810, 480], [810, 440], [792, 440]], col(T("hp_supply")), m.hp, hpDhw ? "Värmepump → växelventil A/B" : "Värmepump → bufferttank");
    pipe([[792, 440], [740, 440], [740, 578], [542, 578], [542, YM]], aCol, m.A, hpDhw ? "Växelventil port A → bufferttankens mittport (T)" : "Värmepump → bufferttankens mittport (T)");
    tee(542, YM, aCol);
    bridge(542, YL, true, aCol);
    // heat pump inflow: T on the bottom parallel pipe (⊔), down and across into the unit
    pipe([[570, YL], [570, 600], [780, 600]], col(botT), m.hp, "Nedre parallellrör (T) → värmepump (inflöde)", 4);
    tee(570, YL, col(botT));
    bridge(570, 578, true, col(botT), 4);
    if (hpDhw) {
      pipe([[828, 440], [975, 440], [975, 410], [1000, 410]], col(m.B > 0 ? T("hp_supply") : dhwT), m.B, "Växelventil port B → varmvattentankens mantel");
      pipe([[1000, 550], [992, 550], [992, 640]], col(m.B > 0 ? T("hp_return") : dhwT), m.B, "Mantel → returen (T) → nedre parallellröret", 4);
      tee(992, 640, col(m.tr));
    }
    if (dhwTank) {
      // cold water: through the coil in the wood tank (preheat), then into the hot-water tank (tap flow is not measured)
      const coldC = col(coil ? Math.min(num(bot, 10), num(dhwT, 10)) : 8);
      if (coil) pipe([[236, 678], [322, 678], [322, 522]], col(8), false, "Kallvatten in till spiralen i vedtanken", 4);
      pipe(coil ? [[418, 522], [418, 662], [1055, 662], [1055, 570]] : [[236, 662], [1055, 662], [1055, 570]], coldC, false, coil ? "Förvärmt kallvatten → varmvattentanken" : "Kallvatten → varmvattentanken", 4);
      bridge(1055, 640, true, coldC, 4);
      pipe([[1110, 400], [1150, 400], [1150, 418]], col(dhwT), false, "Varmvatten ut");
    }

    // ---- equipment ----
    let eq = "";
    // wood boiler
    if (wood) eq += `<g class="hit" data-more="${esc(E.burning)}" tabindex="0" role="button" aria-label="${esc(`Vedpanna: ${burning ? "eldas" : "släckt"}`)}">
      <text x="50" y="112" class="eq">Vedpanna</text>
      <rect x="150" y="122" width="24" height="70" rx="3" class="metal"/>${burning ? `<g class="smoke"><circle cx="162" cy="110" r="7"/><circle cx="170" cy="96" r="9"/><circle cx="160" cy="80" r="11"/></g>` : ""}
      <rect x="45" y="190" width="165" height="16" rx="5" class="metal"/>
      <rect x="50" y="204" width="155" height="246" rx="10" class="body"/>
      <rect x="74" y="228" width="107" height="74" rx="7" class="door"/>
      <rect x="74" y="318" width="107" height="84" rx="7" class="door"/>
      <rect x="86" y="330" width="83" height="60" rx="5" class="firebox"/>
      ${burning ? `<rect x="86" y="330" width="83" height="60" rx="5" class="fireglow"/>
        <g class="flames"><path class="f1" d="M103,388 C96,372 106,362 104,348 C114,358 118,366 116,378 C121,372 122,366 121,360 C130,370 132,380 127,388 Z"/>
        <path class="f2" d="M126,388 C121,376 129,368 129,356 C138,366 142,374 140,388 Z"/><path class="f3" d="M146,388 C142,378 148,371 148,362 C155,370 158,378 156,388 Z"/></g>` :
        `<g class="embers"><circle cx="110" cy="384" r="2.2"/><circle cx="124" cy="386" r="1.8"/><circle cx="138" cy="384" r="2"/></g>`}
      <circle cx="171" cy="265" r="4" class="metal"/><circle cx="171" cy="360" r="4" class="metal"/>
    </g>`;
    if (wood) eq += tag(50, 462, "Panna", burning ? "Eldas" : "Släckt", { w: 76, hot: burning, ent: E.burning });
    if (wood) eq += tag(132, 462, "Ändring 1 h", `${T("rise") > 0 ? "+" : ""}${fmtN(T("rise"), 1)} °C`, { w: 92, ent: E.rise });
    if (wood) eq += pump(252, 232, m.b > 0, "Laddpump", 0);
    // tanks
    if (wood) eq += vessel(300, 110, 155, 412, "w", `Vedtank · ${fmtN(vW)} L`, top, bot, T("wood_kwh"), E.top, kwhCap(vW, 85));
    eq += vessel(560, 110, 150, 412, "b", `Bufferttank · ${fmtN(vB)} L`, NaN, buf, Math.max(0, kwhCap(vB, buf)), E.buffer, kwhCap(vB, bufMax));
    // DHW coil inside the wood tank
    if (coil) eq += `<path d="M322,522 V410 ${[0, 1, 2, 3, 4].map((i) => `C306,${404 - i * 13} 434,${402 - i * 13} 418,${396 - i * 13}`).join(" ")} M418,522 V${396 - 4 * 13}" class="coil" fill="none"/>`;
    if (coil) eq += `<text x="370" y="${396 - 5 * 13 - 6}" text-anchor="middle" class="sub">förvärmning</text>`;
    if (coil) eq += `<text x="232" y="682" class="tl" text-anchor="end">kallvatten in</text>`;
    if (dhwTank) eq += `<text x="736" y="682" class="tl" text-anchor="middle">${coil ? "förvärmt kallvatten → varmvattentanken" : "kallvatten → varmvattentanken"}</text>`;
    // hot-water tank: jacket (mantel) heated from the heat pump via port B, inner tank = DHW
    if (dhwTank) {
      const x = 1000, y = 370, w = 110, h = 200, g = 9;
      const shape = (x, y, w, h, r) => `M${x},${y + r} Q${x},${y} ${x + w / 2},${y} Q${x + w},${y} ${x + w},${y + r} V${y + h - r} Q${x + w},${y + h} ${x + w / 2},${y + h} Q${x},${y + h} ${x},${y + h - r} Z`;
      const jT = flowB ? T("hp_supply") : dhwT;
      const set = T("dhw_set");
      eq += `<g class="hit" data-more="${esc(E.dhw)}" tabindex="0" role="button" aria-label="${esc(`Varmvattentank ${fmtN(vD)} liter: ${fmtN(dhwT, 1)} °C${Number.isFinite(set) ? `, börvärde ${fmtN(set)} °C` : ""}; mantel ${flowB ? "laddas från värmepumpen" : "i vila"}`)}">
        <text x="${x}" y="${y - 12}" class="eq">VV-tank · ${esc(fmtN(vD))} L</text>
        <path d="${shape(x, y, w, h, 30)}" fill="${col(jT)}" class="shell"/>
        ${flowB ? "" : `<path d="${shape(x, y, w, h, 30)}" fill="rgba(0,0,0,.32)"/>`}
        ${flowB ? `<path d="${shape(x, y, w, h, 30)}" fill="none" stroke="var(--fire)" stroke-width="2" class="glow"/>` : ""}
        <path d="${shape(x + g, y + g, w - 2 * g, h - 2 * g, 24)}" fill="${col(dhwT)}" stroke="rgba(0,0,0,.25)"/>
        <path d="${shape(x + g, y + g, w - 2 * g, h - 2 * g, 24)}" fill="url(#mvws)"/>
        <text x="${x + w / 2}" y="${y + 92}" text-anchor="middle" class="big">${esc(fmtN(dhwT, 1))}°</text>
        <text x="${x + w / 2}" y="${y + 108}" text-anchor="middle" class="sub">varmvatten</text>
        ${Number.isFinite(set) ? `<text x="${x + w / 2}" y="${y + 126}" text-anchor="middle" class="sub">börvärde ${esc(fmtN(set))}°</text>` : ""}
        <text x="${x + w / 2}" y="${y + h - 22}" text-anchor="middle" class="sub">mantel</text>
        <circle cx="${x + g + 4}" cy="${y + 88}" r="4" class="probe"/></g>`;
      eq += `<g class="hit" data-more="${esc(E.dhw)}" tabindex="0" role="button" aria-label="Varmvatten ut">
        <rect x="1142" y="416" width="16" height="10" rx="3" class="metal"/><circle cx="1150" cy="436" r="3" class="drip"/></g>`;
    }
    // A/B diverter valve on the heat pump flow (position from the optimizer's DHW command)
    if (hpDhw) {
      eq += `<g class="hit" data-more="${esc(E.dhw_state)}" tabindex="0" role="button" aria-label="${esc(`Växelventil A/B i läge ${bPos ? "B, laddar varmvattentanken" : "A, laddar bufferttanken"}`)}" transform="translate(0,40)">
        <path d="M792,388 L810,400 L792,412 Z" class="valve" style="${!bPos ? "fill:var(--s-good)" : ""}"/>
        <path d="M828,388 L810,400 L828,412 Z" class="valve" style="${bPos ? "fill:var(--s-good)" : ""}"/>
        <path d="M798,418 L810,400 L822,418 Z" class="valve"/>
        <line x1="810" y1="400" x2="810" y2="380" class="stem"/><rect x="800" y="368" width="20" height="14" rx="3" class="metal"/>
        <text x="786" y="394" text-anchor="end" class="tl">A</text><text x="834" y="394" class="tl">B</text>
        <text x="810" y="360" text-anchor="middle" class="tl">växelventil A/B</text></g>`;
    }
    // 4-way mixing valve between the tanks: mixes from the middle of each tank; motor actuator offline
    if (valve) eq += `<g class="hit" data-more="${esc(E.valve)}" tabindex="0" role="button" aria-label="${esc(`Shuntventil 4-vägs mellan tankarna, motor offline, framledning ${fmtN(T("valve"), 1)} °C`)}">
      <path d="M489,302 L507,316 L489,330 Z M525,302 L507,316 L525,330 Z M493,334 L507,316 L521,334 Z M493,298 L507,316 L521,298 Z" class="valve"/>
      <circle cx="507" cy="316" r="4" class="stem-dot"/>
      <line x1="512" y1="309" x2="526" y2="290" class="stem"/>
      <rect x="518" y="262" width="34" height="28" rx="4" class="actuator"/>
      <text x="535" y="281" text-anchor="middle" class="act-t">M</text>
      <circle cx="547" cy="267" r="3" class="led"/></g>`;
    if (valve) {
      const pos = T("valve_pos");
      const cmd = this._s("valve_cmd");
      eq += tag(518, 16, wood ? "Shunt 4-vägs" : "Shunt", Number.isFinite(pos) ? `Läge ${fmtN(pos > 1 ? pos : pos * 100)} %` : cmd ? `Styrd · ${fmtN(num(cmd.state), 1)}` : "Motor offline",
        { w: 124, ent: Number.isFinite(pos) ? E.valve_pos : cmd ? E.valve_cmd : E.valve });
    }
    eq += pump(880, 70, m.h > 0, this._s("house_pump") ? "Shuntpump" : "Shuntpump (antagen)", 0);
    eq += tag(842, 102, "Framledning", `${fmtN(T("valve"), 1)} °C`, { w: 108, hot: valveOn, ent: E.valve });
    // consumers
    eq += `<g class="hit" data-more="${esc(E.indoor)}" tabindex="0" role="button" aria-label="${esc(`Övervåning, inne ${fmtN(T("indoor"), 1)} °C`)}">
      <text x="990" y="44" class="eq">Övervåning · ${ze.upper_zone === "floor" ? "golvvärme" : "radiatorer"}</text>
      <rect x="990" y="56" width="180" height="86" rx="6" class="rad"/>
      ${Array.from({ length: 11 }, (_, i) => `<rect x="${998 + i * 15.5}" y="62" width="10" height="74" rx="4" class="fin" style="fill:${col(T("valve"))}"/>`).join("")}</g>`;
    eq += tag(990, 150, "Inne", `${fmtN(T("indoor"), 1)} °C`, { w: 86, ent: E.indoor });
    if (twoZone) eq += `<g class="hit" data-more="${esc(E.slab)}" tabindex="0" role="button" aria-label="${esc(`Nedervåning, golv ${fmtN(T("slab"), 1)} °C`)}">
      <text x="990" y="210" class="eq">Nedervåning · ${ze.lower_zone === "radiators" ? "radiatorer" : "golvvärme"}</text>
      <rect x="990" y="220" width="180" height="76" rx="4" class="slab"/>
      <path class="loop" d="M990,234 H1156 a6,6 0 0 1 0,12 H1004 a6,6 0 0 0 0,12 H1156 a6,6 0 0 1 0,12 H1004 a6,6 0 0 0 0,12 H1170 V282" fill="none" stroke="${col(T("slab"))}" stroke-width="3.2" stroke-linejoin="round"/></g>`;
    if (twoZone) eq += tag(1080, 150, "Golv", `${fmtN(T("slab"), 1)} °C`, { w: 86, ent: E.slab });
    // heat pump outdoor unit
    {
      const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const fault = this._on("hp_fault"), offline = this._s("hp_online")?.state === "off";
      eq += `<g class="hit" data-more="${esc(E.hp_power)}" tabindex="0" role="button" aria-label="${esc(`Värmepump ${hpOn ? "går" : "står"}${fault ? ", larm" : ""}${offline ? ", offline" : ""}, ${fmtN(T("hp_power"), 2)} kW`)}">
      <text x="826" y="472" class="eq">Värmepump · utedel</text>
      <g transform="translate(-10,78)">
      <rect x="790" y="402" width="200" height="130" rx="10" class="body"/>
      <circle cx="858" cy="467" r="50" class="grille"/>
      <g class="fan">
        ${[0, 120, 240].map((a) => `<path d="M858,467 C850,440 870,428 878,436 C884,444 870,456 858,467 Z" transform="rotate(${a} 858 467)" class="blade"/>`).join("")}
        <circle cx="858" cy="467" r="6" class="metal"/>
        ${hpOn && !reduce ? `<animateTransform attributeName="transform" type="rotate" from="0 858 467" to="360 858 467" dur="1.2s" repeatCount="indefinite"/>` : ""}</g>
      <rect x="924" y="420" width="52" height="30" rx="4" class="lcd"/>
      <text x="950" y="440" text-anchor="middle" class="lcdt">${esc(fmtN(T("hp_supply"), 0))}°</text>
      <circle cx="936" cy="470" r="5" class="led ${hpOn ? "on" : ""}"/><circle cx="954" cy="470" r="5" class="led ${fault ? "warn" : defrost ? "warn" : ""}"/>
      <text x="950" y="500" text-anchor="middle" class="sub">${offline ? "offline" : fault ? "larm" : hpOn ? (defrost ? "avfrostar" : "går") : "står"}</text></g></g>`;
    }
    eq += tag(730, 340, "Ute", `${fmtN(T("outdoor"), 1)} °C`, { w: 70, ent: E.outdoor });
    eq += tag(806, 340, "Effekt el", `${fmtN(T("hp_power"), 2)} kW`, { w: 86, hot: hpOn, ent: E.hp_power });
    eq += tag(898, 340, "Fram / retur", `${fmtN(T("hp_supply"), 0)}/${fmtN(T("hp_return"), 0)} °C`, { w: 90, ent: E.hp_supply });

    const grad = (light ? TEMP_STOPS.light : TEMP_STOPS.dark).map(([t, c], i, a) => `rgb(${c.join(",")}) ${((t - a[0][0]) / (a[a.length - 1][0] - a[0][0])) * 100}%`).join(",");
    const desc = `Processbild. Vedpanna ${burning ? "eldas" : "släckt"}; vedtank ${fmtN(top, 1)} °C upptill och ${fmtN(bot, 1)} °C nertill; bufferttank ${fmtN(buf, 1)} °C; varmvatten ${fmtN(dhwT, 1)} °C; värmepump ${hpOn ? (bPos ? "laddar varmvatten" : "laddar bufferttanken") : "står"}; framledning ${fmtN(T("valve"), 1)} °C; ute ${fmtN(T("outdoor"), 1)} °C.`;
    return `<section class="c mimic" aria-label="Processbild">
      <div class="chd"><span class="ct">Processbild</span><span class="cs">färg = temperatur · pilar rör sig vid flöde · tryck på en komponent för detaljer</span>
        <span class="r legendbar"><span>20 °C</span><span class="grad" style="background:linear-gradient(90deg,${grad})"></span><span>82 °C</span></span></div>
      <div class="mwrap"><svg viewBox="0 0 1200 700" role="img" aria-label="${esc(desc)}">${pipes}${arrows}${eq}${front}${over}</svg></div>
      <div class="swipe">← svep för att se hela anläggningen →</div>${this._flowReadout(F, { ...RS, bPos, wood, valve })}</section>`;
  }

  // ---- rings + advice ------------------------------------------------------------
  _ring(value, max, label, sub, color) {
    const v = num(value);
    const has = Number.isFinite(v);
    const frac = has ? Math.max(0, Math.min(1, v / max)) : 0;
    const C = 2 * Math.PI * 42;
    const arc = C * 0.75;
    return `<div class="ring" role="img" aria-label="${esc(`${label}: ${has ? fmtN(v) : "–"} %, ${sub}`)}">
      <svg viewBox="0 0 120 112"><g transform="rotate(135 60 60)">
        <circle cx="60" cy="60" r="42" fill="none" stroke="var(--nd-track)" stroke-width="8" stroke-linecap="round" stroke-dasharray="${arc} ${C}"/>
        ${has && frac > 0 ? `<circle cx="60" cy="60" r="42" fill="none" stroke="${color}" stroke-width="8" stroke-linecap="round" stroke-dasharray="${Math.max(0.01, arc * frac)} ${C}"/>` : ""}</g>
        <text class="rv" x="60" y="63" text-anchor="middle">${has ? esc(fmtN(v)) : "–"}</text>
        <text class="ru" x="60" y="80" text-anchor="middle">%</text></svg>
      <div class="rl">${esc(label)}<br><b>${esc(sub)}</b></div></div>`;
  }

  _estimate() {
    // Average discharge over the last 6 h (only when no burn happened in that window).
    const list = this._hist?.pts[this._config.entities.tot_kwh] || [];
    const now = this._v("tot_kwh");
    const t6 = Date.now() - 6 * 3600e3;
    const before = list.filter((p) => p[0] <= t6).pop();
    const burnedRecently = (this._burns || []).some((b) => (b.end ?? Date.now()) > t6);
    if (!before || burnedRecently || !Number.isFinite(now)) return null;
    const rate = (before[1] - now) / 6;
    if (rate < 0.15 || now < 0.5) return null;
    return { rate, hours: now / rate };
  }

  _rings() {
    const tot = this._v("tot_pct");
    const wood = (this._v("wood_kwh") / TANK_KWH) * 100;
    const buf = (this._v("buf_kwh") / TANK_KWH) * 100;
    const est = this._estimate();
    const totColor = tot < 15 ? "var(--s-warn)" : "var(--s-good)";
    const estHtml = tot < 5 && !this._on("burning")
      ? `<div class="est">${icon("clock")}<span>Tankarna är i princip tomma: under 30 °C räknas inte som lagrad värme.</span></div>`
      : this._on("burning")
      ? `<div class="est">${icon("flame")}<span>Tankarna laddas just nu.</span></div>`
      : est
        ? `<div class="est">${icon("clock")}<span>Räcker cirka <b>${esc(fmtN(est.hours, est.hours < 10 ? 1 : 0))} h</b> i samma takt (${esc(fmtN(est.rate, 1))} kWh/h senaste 6 h)</span></div>`
        : `<div class="est">${icon("clock")}<span>${tot < 5 ? "Tankarna är i princip tomma (under 30 °C räknas inte)." : "Ingen tydlig urladdning senaste 6 h."}</span></div>`;
    return `<section class="c" aria-label="Laddning"><div class="chd"><span class="ct">Laddning</span><span class="cs">värme över 30 °C · full vid 85 °C</span></div>
      <div class="rings">
        ${this._ring(wood, 100, "Vedtank", `${fmtN(this._v("wood_kwh"), 1)} kWh`, "var(--c-a)")}
        ${this._ring(buf, 100, "Buffert", `${fmtN(this._v("buf_kwh"), 1)} kWh`, "var(--c-c)")}
        ${this._ring(tot, 100, "Totalt", `${fmtN(this._v("tot_kwh"), 1)} kWh`, totColor)}
      </div>${estHtml}</section>`;
  }

  _advice() {
    const wood = this._on("wood_cheaper");
    const wc = this._s("wood_cheaper")?.attributes || {};
    const adv = this._s("advisor");
    const price = this._v("price");
    const rows = [];
    rows.push(`<div class="ar"><span class="ib ${wood ? "on" : "good"}">${icon(wood ? "flame" : "hp")}</span><span>${wood
      ? `<b>Ved är billigare</b> än värmepumpen just nu${Number.isFinite(num(wc.sek_per_kwh)) ? ` (ved ≈ ${esc(fmtN(wc.sek_per_kwh, 2))} kr/kWh)` : ""}.`
      : `<b>Värmepumpen är billigare</b> än ved just nu${Number.isFinite(num(wc.sek_per_kwh)) ? ` · ved ≈ ${esc(fmtN(wc.sek_per_kwh, 2))} kr/kWh` : ""}.`}</span></div>`);
    rows.push(`<div class="ar"><span class="ib">${icon("coin")}</span><span>Elpris nu <b>${esc(fmtN(price, 2))} kr/kWh</b></span></div>`);
    const a = adv?.attributes || {};
    const act = adv?.state;
    rows.push(`<div class="ar"><span class="ib">${icon("moon")}</span><span>${act && act !== "none" && act !== "unknown" && act !== "unavailable"
      ? `<b>Nattråd:</b> ${esc(String(act).replace(/_/g, " "))}${a.when ? ` · ${esc(a.when)}` : ""}${a.reason ? `<br>${esc(a.reason)}` : ""}`
      : "Inget nattråd från optimeraren i kväll."}</span></div>`);
    const est = this._estimate();
    const tot = this._v("tot_pct");
    rows.push(`<div class="ar"><span class="ib ${this._on("burning") ? "on" : ""}">${icon("clock")}</span><span>${this._on("burning")
      ? "Tankarna laddas just nu."
      : tot < 5 ? "Tankarna är i princip tomma: under 30 °C räknas inte som lagrad värme."
        : est ? `Värmen räcker cirka <b>${esc(fmtN(est.hours, est.hours < 10 ? 1 : 0))} h</b> i samma takt (${esc(fmtN(est.rate, 1))} kWh/h senaste 6 h).`
          : "Ingen tydlig urladdning de senaste 6 timmarna."}</span></div>`);
    if (this._on("near_full")) rows.push(`<div class="ar"><span class="ib on">${icon("arrow")}</span><span>Vedtanken är nära full och <b>laddar även bufferttanken</b>.</span></div>`);
    return `<section class="c third" aria-label="Råd"><div class="chd"><span class="ct">Råd</span><span class="cs">från Heat Pump Optimizer</span></div><div class="adv">${rows.join("")}</div></section>`;
  }

  // ---- charts --------------------------------------------------------------------
  _chartTanks() {
    const E = this._config.entities;
    this._charts.tanks = {
      h: 230, unit: "°C", bands: true,
      series: [
        { name: "Vedtank övre", color: "var(--c-a)", pts: this._series(E.top) },
        { name: "Vedtank nedre", color: "var(--c-b)", pts: this._series(E.bottom) },
        { name: "Bufferttank", color: "var(--c-c)", pts: this._series(E.buffer) },
      ],
    };
    return `<section class="c third"><div class="chd"><span class="ct">Tankarna</span><span class="cs">48 h · medel per 10 min</span></div>
      <div class="lg"><span><i style="background:var(--c-a)"></i>Vedtank övre <b>${esc(fmtN(this._v("top"), 1))} °C</b></span><span><i style="background:var(--c-b)"></i>Vedtank nedre <b>${esc(fmtN(this._v("bottom"), 1))} °C</b></span><span><i style="background:var(--c-c)"></i>Bufferttank <b>${esc(fmtN(this._v("buffer"), 1))} °C</b></span><span><i class="band"></i>Eldning</span></div>
      <div class="chart" style="--h:230px" data-chart="tanks"></div></section>`;
  }

  _chartHouse() {
    const E = this._config.entities;
    this._charts.house = {
      h: 230, unit: "°C", bands: true,
      series: [
        { name: "Varmvatten", color: "var(--c-a)", pts: this._series(E.dhw) },
        { name: "Framledning", color: "var(--c-b)", pts: this._series(E.valve) },
        { name: "Ute", color: "var(--c-c)", pts: this._series(E.outdoor) },
      ],
    };
    return `<section class="c third"><div class="chd"><span class="ct">Ut i huset</span><span class="cs">48 h · medel per 10 min</span></div>
      <div class="lg"><span><i style="background:var(--c-a)"></i>Varmvatten <b>${esc(fmtN(this._v("dhw"), 1))} °C</b></span><span><i style="background:var(--c-b)"></i>Framledning <b>${esc(fmtN(this._v("valve"), 1))} °C</b></span><span><i style="background:var(--c-c)"></i>Ute <b>${esc(fmtN(this._v("outdoor"), 1))} °C</b></span><span><i class="band"></i>Eldning</span></div>
      <div class="chart" style="--h:230px" data-chart="house"></div></section>`;
  }

  _drawCharts() {
    (this.shadowRoot?.querySelectorAll("[data-chart]") || []).forEach((el) => {
      const cfg = this._charts[el.dataset.chart];
      if (cfg) this._drawChart(el, cfg);
    });
  }

  _drawChart(el, cfg) {
    const w = el.clientWidth;
    const h = el.clientHeight;
    if (!w || !h) return;
    const spark = !!cfg.spark;
    const pad = spark ? { l: 0, r: 0, t: 3, b: 2 } : { l: 0, r: 0, t: 8, b: 22 };
    const pts0 = cfg.series[0].pts;
    if (!pts0.length) {
      el.innerHTML = "";
      return;
    }
    const t0 = pts0[0][0], t1 = pts0[pts0.length - 1][0];
    const vals = cfg.series.flatMap((s) => s.pts.map((p) => p[1]).filter((v) => v != null && Number.isFinite(v)));
    if (!vals.length) {
      el.innerHTML = "";
      return;
    }
    let lo = Math.min(...vals), hi = Math.max(...vals);
    if (spark) {
      const padv = Math.max(0.5, (hi - lo) * 0.12);
      lo -= padv;
      hi += padv;
    } else {
      lo = Math.floor((lo - 1) / 10) * 10;
      hi = Math.ceil((hi + 1) / 10) * 10;
      if (hi - lo < 20) hi = lo + 20;
    }
    const X = (t) => pad.l + ((t - t0) / (t1 - t0 || 1)) * (w - pad.l - pad.r);
    const Y = (v) => pad.t + (1 - (v - lo) / (hi - lo || 1)) * (h - pad.t - pad.b);
    let g = "";
    let bands = "";
    if (!spark) {
      const step = (hi - lo) / 10 > 4 ? 20 : 10;
      for (let v = lo; v <= hi + 0.01; v += step) {
        const y = Y(v);
        g += `<line class="gl" x1="0" x2="${w}" y1="${y}" y2="${y}"/>`;
        if (v > lo) g += `<text x="0" y="${y - 5}">${esc(fmtN(v))} °C</text>`;
      }
      const maxLabels = Math.max(2, Math.floor(w / 70));
      const spanH = (t1 - t0) / 3600e3;
      const stepH = [3, 6, 12, 24].find((s) => spanH / s <= maxLabels) || 24;
      const start = new Date(t0);
      start.setMinutes(0, 0, 0);
      for (let t = start.getTime(); t < t1; t += 3600e3) {
        const d = new Date(t);
        if (d.getHours() % stepH) continue;
        const x = X(t);
        if (x < 18 || x > w - 18) continue;
        g += `<text x="${x}" y="${h - 4}" text-anchor="middle">${esc(d.getHours() === 0 ? d.toLocaleDateString("sv-SE", { weekday: "short" }) : hhmm(t))}</text>`;
      }
      if (cfg.bands) {
        for (const b of this._burns || []) {
          const s = Math.max(b.start, t0), e = Math.min(b.end ?? t1, t1);
          if (e <= s) continue;
          bands += `<rect class="band" x="${X(s)}" y="${pad.t}" width="${Math.max(2, X(e) - X(s))}" height="${h - pad.t - pad.b}" rx="3"/>`;
          if (X(e) - X(s) > 34) bands += `<text class="bandt" x="${X(s) + 5}" y="${pad.t + 12}">eldning</text>`;
        }
      }
    }
    let defs = "", paths = "";
    cfg.series.forEach((s, si) => {
      const segs = [];
      let cur = [];
      for (const [t, v] of s.pts) {
        if (v == null || !Number.isFinite(v)) {
          if (cur.length) segs.push(cur);
          cur = [];
        } else cur.push([X(t), Y(v)]);
      }
      if (cur.length) segs.push(cur);
      const id = `vg${el.dataset.chart}${si}`;
      if (spark) defs += `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s.color}" stop-opacity=".28"/><stop offset="1" stop-color="${s.color}" stop-opacity="0"/></linearGradient>`;
      for (const seg of segs) {
        const line = seg.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`).join("");
        if (spark && seg.length > 1) paths += `<path d="${line}L${seg[seg.length - 1][0].toFixed(1)},${h}L${seg[0][0].toFixed(1)},${h}Z" fill="url(#${id})"/>`;
        paths += seg.length > 1 ? `<path class="ln" d="${line}" stroke="${s.color}" style="stroke-width:${spark ? 1.6 : 2}"/>` : "";
      }
    });
    el.innerHTML = `<svg aria-hidden="true"><defs>${defs}</defs>${bands}${g}${paths}<g class="hov"></g><rect x="0" y="0" width="${w}" height="${h}" fill="transparent"/></svg>${spark ? "" : `<div class="tip"></div>`}`;
    if (spark) return;
    const tip = el.querySelector(".tip");
    const hov = el.querySelector(".hov");
    const leave = () => {
      tip.style.opacity = 0;
      hov.innerHTML = "";
    };
    el.onpointermove = el.onpointerdown = (ev) => {
      const r = el.getBoundingClientRect();
      const t = t0 + ((ev.clientX - r.left) / w) * (t1 - t0);
      let i = Math.round((t - t0) / ((t1 - t0) / (pts0.length - 1)));
      i = Math.max(0, Math.min(pts0.length - 1, i));
      const tt = pts0[i][0];
      const xs = X(tt);
      const inBurn = (this._burns || []).some((b) => tt >= b.start && tt <= (b.end ?? Date.now()));
      hov.innerHTML = `<line class="xh" x1="${xs}" x2="${xs}" y1="${pad.t}" y2="${h - pad.b}"/>` +
        cfg.series.map((s) => (Number.isFinite(s.pts[i][1]) ? `<circle class="hd" cx="${xs}" cy="${Y(s.pts[i][1])}" r="4.5" fill="${s.color}"/>` : "")).join("");
      tip.innerHTML = `<div class="tt">${esc(dayLabel(tt))} ${esc(hhmm(tt))}</div>` +
        cfg.series.map((s) => `<div class="tr"><i style="background:${s.color}"></i>${esc(s.name)}<b>${Number.isFinite(s.pts[i][1]) ? esc(fmtN(s.pts[i][1], 1)) + " °C" : "–"}</b></div>`).join("") +
        (inBurn ? `<div class="fire">● eldning pågick</div>` : "");
      tip.style.opacity = 1;
      const tw = tip.offsetWidth;
      tip.style.left = `${Math.max(0, Math.min(w - tw, xs + (xs > w / 2 ? -tw - 12 : 12)))}px`;
      tip.style.top = "4px";
    };
    el.onpointerleave = leave;
  }
}

if (!customElements.get("vedpanna-card")) customElements.define("vedpanna-card", VedpannaCard);
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "vedpanna-card")) {
  window.customCards.push({ type: "vedpanna-card", name: "Vedpanna", description: "Vedpanna, ackumulatortankar, systemskiss och historik" });
}
console.info(`%c vedpanna-card ${VP_VERSION} `, "background:#e76624;color:#fff;border-radius:4px");
