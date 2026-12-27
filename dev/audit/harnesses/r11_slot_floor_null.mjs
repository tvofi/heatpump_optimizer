// R11-REINTAKE-card-slot-floor: the null control over the plan editor's slot
// targets, one probe in four arms (design/r11-reintake-card-slot-floor
// 1d44d8e6, "Null control"). Per `.slot-hit` in every render m1_browser.mjs
// draws, it counts:
//
//   (a) under_floor: a border box under 23.95 px, or 43.95 px under a coarse
//       pointer (pointer=coarse or the coarse_pointer state), D4-criteria F1
//       as m1_slots.mjs counts it;
//
//   (b) foreign_cover: an ink rect in the target's lane that the target
//       overlaps and that is not one of its runs (`data-members`, else
//       `data-index`; a run's ink is found by its start handle's x);
//
//   (c) route_mismatch: a tap (pointerdown + pointerup), a right-click or a
//       Delete dispatched on the target at its centre whose remove rows are
//       not its runs. It also flags a shared target that removes without a
//       menu, or one that does not remove a single slot on Delete;
//
//   handles_outside: a `.slot-handle` (no tabindex, no role: the resize grip
//       on a run's ink edge) not lying wholly inside the target of its run,
//       so a press on it could not be read as a sub-region of that target.
//
// The draft is restored after every press.
//
//   HPO_PLANDATA=<plan_view.py payload> node dev/audit/harnesses/r11_slot_floor_null.mjs \
//     <git ref | WORKTREE> [perturb | option2]
//
// Arms: the base ref (under_floor red); `perturb`, m1_slots.mjs's PERTURB=1
// (overlap kept, foreign_cover red); `option2`, every free target under the
// floor grown to it centred over its neighbours' inks (foreign_cover red);
// the head (all three zero). The tree is the ref's own (git archive), so the
// card and m1_browser.mjs are measured at the same commit. VPS, POINTER,
// LANGS, STATES, THEMES, MOTION and WORKERS pass through to m1_browser.mjs.
// Needs Playwright's Chromium; no network.

import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync } from "node:fs";
import os from "node:os";
import path from "node:path";

const [ref = "WORKTREE", arm = ""] = process.argv.slice(2);
const tmp = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "slotnull-"));
let tree = process.cwd();
if (ref !== "WORKTREE") {
  tree = path.join(tmp, "tree");
  execFileSync("mkdir", ["-p", tree]);
  // argv arrays, no shell: the ref resolves to a commit id before it reaches
  // `git archive`, so neither a shell nor git's option parser reads it.
  const sha = execFileSync("git", ["rev-parse", "--verify", "--quiet", "--end-of-options", `${ref}^{commit}`],
    { encoding: "utf8" }).trim();
  if (!/^[0-9a-f]{40,64}$/.test(sha)) { console.error(`not a commit: ${ref}`); process.exit(2); }
  const tar = path.join(tmp, "tree.tar");
  execFileSync("git", ["archive", "--format=tar", "-o", tar, sha]);
  execFileSync("tar", ["-x", "-f", tar, "-C", tree]);
}
const PERTURB = {
  "": [],
  perturb: [["    if (t[p].r <= t[p + 1].l) continue;", "    continue;"]],
  option2: [[
    "  order.forEach((i, p) => { out[i] = { left: t[p].l, right: t[p].r }; });",
    "  t.forEach((q, p) => { if (free[p] && q.r - q.l < minTarget - 1e-6) { const m = (q.l + q.r) / 2; q.l = m - minTarget / 2; q.r = m + minTarget / 2; } });\n" +
    "  order.forEach((i, p) => { out[i] = { left: t[p].l, right: t[p].r }; });",
  ]],
}[arm];
if (!PERTURB) { console.error(`unknown arm ${arm}`); process.exit(2); }

const PROBE = `(async () => {
  const root = c.shadowRoot;
  const svgs = () => [...root.querySelectorAll(".chartwrap svg")];
  const num = (e, a) => Number(e.getAttribute(a));
  const out = { dims: [], foreign: 0, route: 0, routed: 0, by: { tap: 0, context: 0, delete: 0 }, handles: 0, handlesOut: 0 };
  const list = [];
  svgs().forEach((svg, k) => {
    const inks = [...svg.querySelectorAll("rect.slot")].map((e) => ({ x1: num(e, "x"), x2: num(e, "x") + num(e, "width"), y: num(e, "y") }));
    const starts = [...svg.querySelectorAll("rect.slot-handle")].filter((h) => h.dataset.edge === "start");
    for (const hit of svg.querySelectorAll("rect.slot-hit")) {
      const b = hit.getBoundingClientRect();
      out.dims.push(Math.min(b.width, b.height));
      const ch = hit.dataset.channel;
      const members = (hit.dataset.members || hit.dataset.index).split(" ");
      const own = starts.filter((h) => h.dataset.channel === ch && members.includes(h.dataset.index)).map((h) => num(h, "x"));
      const hx1 = num(hit, "x"), hx2 = hx1 + num(hit, "width"), hy = num(hit, "y");
      for (const ink of inks) {
        if (ink.y !== hy || own.some((x) => Math.abs(x - ink.x1) < 0.01)) continue;
        if (hx1 < ink.x2 - 0.01 && hx2 > ink.x1 + 0.01) out.foreign++;
      }
      list.push({ k, ch, index: hit.dataset.index, members });
    }
    const hits = [...svg.querySelectorAll("rect.slot-hit")];
    for (const h of svg.querySelectorAll("rect.slot-handle")) {
      out.handles++;
      const t = hits.find((e) => e.dataset.channel === h.dataset.channel &&
        (e.dataset.members || e.dataset.index).split(" ").includes(h.dataset.index));
      const x1 = num(h, "x"), x2 = x1 + num(h, "width");
      if (!t || h.hasAttribute("tabindex") || h.hasAttribute("role") ||
        x1 < num(t, "x") - 0.01 || x2 > num(t, "x") + num(t, "width") + 0.01) out.handlesOut++;
    }
  });
  const saved = JSON.stringify(c.manual.draft());
  const restore = () => {
    c.lanes.closeMenu();
    const d = JSON.parse(saved);
    for (const ch of Object.keys(d)) c.lanes.commitRuns(ch, d[ch]);
    c.render();
  };
  for (const t of list) for (const act of ["tap", "context", "delete"]) {
    restore();
    const svg = svgs()[t.k];
    const el = svg && [...svg.querySelectorAll("rect.slot-hit")].find((e) => e.dataset.channel === t.ch && e.dataset.index === t.index);
    out.routed++;
    if (!el) { out.route++; out.by[act]++; continue; }
    const b = el.getBoundingClientRect();
    const o = { clientX: (b.left + b.right) / 2, clientY: (b.top + b.bottom) / 2, bubbles: true, composed: true, cancelable: true, pointerId: 1, isPrimary: true, button: act === "context" ? 2 : 0 };
    const before = (c.manual.draft()[t.ch] || []).length;
    if (act === "tap") { el.dispatchEvent(new PointerEvent("pointerdown", o)); el.dispatchEvent(new PointerEvent("pointerup", o)); }
    else if (act === "context") el.dispatchEvent(new MouseEvent("contextmenu", o));
    else el.dispatchEvent(new KeyboardEvent("keydown", { key: "Delete", bubbles: true, composed: true, cancelable: true }));
    const menu = root.querySelector(".slot-menu");
    const rows = menu ? [...menu.querySelectorAll("button")].map((x) => x.dataset.act === "remove" ? (x.dataset.index === undefined ? t.index : x.dataset.index) : "add") : [];
    const after = (c.manual.draft()[t.ch] || []).length;
    const ok = act === "delete" && t.members.length === 1
      ? after === before - 1 && !menu
      : after === before && JSON.stringify(rows) === JSON.stringify(t.members);
    if (!ok) { out.route++; out.by[act]++; }
  }
  restore();
  return out;
})()`;

const OUT = path.join(tmp, "out");
execFileSync("mkdir", ["-p", OUT]);
const env = { ...process.env, OUT, LIGHT: "1", PROBE, HPO_PERTURB: JSON.stringify(PERTURB), WORKERS: process.env.WORKERS || "4" };
execFileSync("node", [path.join(tree, "dev/audit/rounds/round11/D4/s1/m1_browser.mjs")],
  { env, cwd: tree, stdio: ["ignore", "ignore", "inherit"] });
const recs = readFileSync(path.join(OUT, "renders.jsonl"), "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
let targets = 0, under = 0, foreign = 0, route = 0, routed = 0, threw = 0, handles = 0, handlesOut = 0;
const by = { tap: 0, context: 0, delete: 0 };
for (const r of recs) {
  const p = r.probe;
  if (!p || typeof p !== "object") { if (p) threw++; continue; }
  const floor = r.pointer === "coarse" || r.state === "coarse_pointer" ? 43.95 : 23.95;
  targets += p.dims.length;
  under += p.dims.filter((d) => d < floor).length;
  foreign += p.foreign; route += p.route; routed += p.routed;
  handles += p.handles; handlesOut += p.handlesOut;
  for (const k of Object.keys(by)) by[k] += p.by[k];
}
console.log(`RESULT arm=${ref}${arm ? "+" + arm : ""}`);
console.log(`RESULT renders=${recs.length}`);
console.log(`RESULT probe_threw=${threw}`);
console.log(`RESULT targets=${targets}`);
console.log(`RESULT under_floor=${under}`);
console.log(`RESULT foreign_cover=${foreign}`);
console.log(`RESULT presses=${routed}`);
console.log(`RESULT route_mismatch=${route}`);
for (const k of Object.keys(by)) console.log(`RESULT route_mismatch_${k}=${by[k]}`);
console.log(`RESULT handles=${handles}`);
console.log(`RESULT handles_outside=${handlesOut}`);
