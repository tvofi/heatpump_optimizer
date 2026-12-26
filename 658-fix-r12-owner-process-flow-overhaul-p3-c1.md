Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-owner-process-flow-overhaul-p3`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Build: R12-OWNER-PROCESS-FLOW-OVERHAUL (pull request 3)

You are the fixer of `R12-OWNER-PROCESS-FLOW-OVERHAUL (pull request 3)`.

Pull requests 1 and 2 (#4821, #4828) are merged. Approved design: `design/r12-owner-process-flow-overhaul-r3` at 5c0b8f785f46. This is the third part, and it is user-facing. Build tvofi's adjustments from the live screenshot review of v11.0.3:
1. Vessels are drawn at a size proportional to each tank's configured volume, within readable minimum and maximum bounds: two 750 L tanks (wood and buffer) draw at equal size, and DHW, buffer and wood tanks scale consistently.
2. An offline house circulation pump (configured without a monitoring entity) is assumed always ON: active styling and flow state. A monitored pump keeps its measured state.
3. The BETA badge from #4799 stays.
plus what the design's third part and the group's carries still owe. Visual proof is part of the work: render every supported setup combination the design's matrix names with the repository's card harness, at phone and desktop width, look at each image yourself, and commit the evidence where the design and `dev/governance/roles/fix-review.md` say. Keep it one reviewable pull request.

## Visual design pass (tvofi, 2026-12-23: improve the visual aesthetic design, without breaking the requirements, within this group)

This is a main deliverable of this pull request, equal to the numbered items above. Act as the visual designer of the Process Flow view
first, then build what you designed, on this one branch.

1. Look before you draw. Render the merged view at main for the setups in the design's matrix, at phone and desktop width, light and dark
   theme, and open every image. Write down what weakens it: hierarchy, spacing and alignment, line weights, vessel and equipment drawing,
   label legibility, colour balance, empty space, how fast the eye finds the source, the flow and the temperatures.
2. Choose one coherent direction and apply it everywhere, instead of separate tweaks. Aim for a calm, precise control-room schematic: clear
   hierarchy from primary flow to secondary detail, consistent stroke weights and corner radii, one icon family, a spacing rhythm on the
   8 px grid, typography from the existing scale with tabular figures, restrained colour where temperature carries the meaning, and vessels
   with believable depth. Remove decoration that carries no information. Add no second animation.
3. Compare at least two candidate directions as rendered images on the same three setups (separate tanks with wood, combi tank, no DHW), pick
   one, and state the reason in the body in functional terms: what became readable, aligned or distinguishable.
4. Iterate on the rendered result: render, look, correct, at least three rounds, until no image shows an overlap, clipped text, a crowded
   label, uneven spacing or a weak contrast.

Requirements that stay fixed (`design.md` sections 1 and 2 at 5c0b8f785f46). If an idea needs one of them changed, leave the idea out and
name it in the body:
- Colours, sizes and fonts only from `CARD_TOKENS`, `CARD_SCALE_TOKENS` and `themeFallbacks`; no raw hex, rgb or hsl in `.pv-*` CSS. It follows
  the user's Home Assistant theme in light and dark.
- Orthogonal pipes on the 8 px grid, thin cased pipes of 3 to 4 px with the warm temperature ramp and its legend, rounded elbows, dots at true
  tees, bridge cutouts at crossings.
- `pv-flow` stays the only animation, runs only where there is flow, and is off under `prefers-reduced-motion`; chevrons stay static.
- Hydraulics, topology, mass balance and routing rules are unchanged: no dead ends, no invented parts, residual below 1e-9 in every plant cell.
- Every reading, the KPI strip, the balance strip and the measured / set / assumed / calculated distinction stay present and readable. Colour is
  never the only carrier of a meaning. Text contrast meets WCAG AA in both themes.
- No horizontal scroll at the widths the design names, every setup combination supported, tap targets usable on a phone.
- The BETA badge stays (a later ruling than the design's removal in part 3), and the vessel-volume and circulation-pump items above hold.
- Existing card tests keep their meaning: never weaken an assertion to fit a look. Budgets are not raised; card size and duplicate rules are
  paid by simplifying the view's own code and CSS.

Evidence: before and after images for the same setups, widths and themes, side by side, committed where the design and `fix-review.md` step 17
say, using only synthetic data. In the body, a table maps each fixed requirement above to the test or image that shows it still holds.
If the numbered items are finished and the visual pass needs longer, keep going on this branch and report progress on the comms ref; do not
hand off without the visual pass.

Repository tvofi/heatpump_optimizer; call the owner tvofi. Read `CLAUDE.md`, `dev/governance/roles/fixer.md` and the rules it loads first,
then the group's entry (brief, carries, files, findings, after) in `git show 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912:dev/audit/rounds/round12/plan/r11/wave-r12-groups.json`
and its ADR in `ADRS.md` beside it (`git fetch --unshallow --tags origin; git fetch origin 56aaa3b951d6ad2db8ec8e1d31d3876ac84a1912`).

Scope: this group's issues and its carries whose finding is live at origin/main, inside the group's own seam. A carry that needs another
group's file or an unbuilt barrier is named in the body as `Carry: <GROUP>` with one line why, never half-built. The plan is under a second
review: if a carry's routing looks wrong, say so in the body and leave it. Every fix has a failing test first and a mutation proof, every
quantified claim a null control. Each feature or fix states its behaviour for every supported setup (no DHW, one zone, several zones, combi
tank, separate tanks, hybrid) with a cell per case that differs. No budget raise, no scorer edit: pay by improving code; if a raise is truly
the only way, stop and say so on the comms ref. `VERSION`, the manifest version, the release notes heading and both claim files stay as on
main unless `claim-files.md` requires a claim.

Speed: scoped always. Run only the affected suites (`GATE_SCOPE=auto`), independent ones in parallel, then the scoped prepr once at the end.
Hand off at the first clean prepr. Do not run `tests/mutation_table.py` over the whole diff; pin the guards you add as you add them, so the
CI pin lane has little to do.

Return: `handoff/r12-owner-process-flow-overhaul-p3` fast-forwarded to your code head, and `handoff-body/r12-owner-process-flow-overhaul-p3` through `tools/audit/seat/body_push.sh` with every
heading `.github/PULL_REQUEST_TEMPLATE.md` requires, the `Closes` lines true for what you built, and the prepr receipt line. The body
describes THIS group. Never open or comment on a pull request. No host paths, no tool names, no session links, no opinions.
