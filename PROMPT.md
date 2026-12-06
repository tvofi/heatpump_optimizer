CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic r11-reintake-card-slot-floor, at head 5e31b97e31ca579b143d5a07dfbd23b64f9c02e2. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit, pull-request body or comment you produce; check your commits with `git log --format=%B` before pushing. Seat key: group=- role=designer dimension=- model=opus seat=designer-r11-reintake-card-slot-floor
Setup: `git fetch --unshallow --tags origin`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`, and on REFUSE stop: report its line as your result and start no work. Run anything heavy in the background with Monitor and no timeout. Never wait in one tool call longer than 240 s; poll again instead. Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render designer --out $HOME/role-pack.md`, then that file in place of your role contract and INSTRUMENTS.md; on REFUSE read those files as before.
Role: read dev/governance/roles/designer.md from main, and follow it exactly. The base is 5e31b97e31ca579b143d5a07dfbd23b64f9c02e2 (`git fetch origin 5e31b97e31ca579b143d5a07dfbd23b64f9c02e2`); name it in the note. Write no production code.
Output: write the note as design.md in a directory of your own and run `bash tools/audit/seat/bus.sh push-design r11-reintake-card-slot-floor <design.md>`, which pushes refs/heads/design/r11-reintake-card-slot-floor; that push is the return signal, and the design/r11-reintake-card-slot-floor tip is the SHA you hand off. You may push only to that ref. Open no pull request, push no handoff ref and write no delivery row.
Never write to any branch except your return refs. Never work around a hook or a refusal; report it in your result instead.
Discovery reads (search, list, read across files) go through Agent subagents, as the frugal routing guard requires: when it refuses inline work, dispatch a haiku or sonnet Agent subagent to do it rather than bypassing the guard; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json.

Brief (snapshotted when this payload was rendered):
DESIGNER seat for R11-REINTAKE-card-slot-floor. The fixer blocked-stopped at handoff-wip/r11-reintake-card-slot-floor ff2ba28dcf3baf00a36f8a44caf35670507fa9db (base origin/main 0718b3c6, no code written). This is a design call, so it comes to you before any rebuild.

THE QUESTION (the fixer's, verbatim): "the brief's fix (grow the boxed-in hot-water slot target to the 44 px coarse floor in `slotHitExtents`) cannot be built without breaking the lane's ink invariants. Which rule gives way?"

Your design note (design/r11-reintake-card-slot-floor) must resolve which invariant yields, and why, on the measured geometry in the fixer's BLOCKED.md quoted below. It must carry a null control: a probe or test that fails when the chosen rule is applied the wrong way (the rule that was meant to hold is violated), and passes when the design's choice is applied, over the same 45 under-floor slot targets the harness counts (slot_under_floor=45, slot_wcag_fail=0, slot_min_px=41). State the cells (viewport, pointer, language, state) the choice covers and the D12 combination matrix. Do not write production code. The design review follows before any fixer is fired.

THE FIXER'S BLOCKED.md (full):
Question: the brief's fix (grow the boxed-in hot-water slot target to the 44 px coarse floor in `slotHitExtents`) cannot be built without breaking the lane's ink invariants. Which rule gives way?

Seat fixer-r11-reintake-card-slot-floor, group R11-REINTAKE-card-slot-floor. Base and head measured: 0718b3c629e8df7da8167fb20d604ccd7ca593e5 (origin/main). No code was written.

## What was measured

Harness (the brief's), at 0718b3c, Playwright chromium-1243, private plan_view.py payload:

    THEMES=light MOTION=reduce PYTHONPATH=tests/hastub node dev/audit/rounds/round11/D4/s1/m1_slots.mjs
    per vp/pointer: {"375/fine":3,"375/coarse":42}
    RESULT slot_targets=1476
    RESULT slot_under_floor=45
    RESULT slot_wcag_fail=0
    RESULT slot_min_px=41

This matches the judge's numbers (45 / 0 / 41).

Each under-floor target was also measured against the space it can take without covering another slot's ink. The space is the gap between the nearest neighbouring ink on each side, in rendered px. The probe is `tests/card_browser.mjs`'s `available` rule, run per `.slot-hit` under 43.95 px through m1_browser.mjs with `VPS=375` (all states, languages and pointers). The cells are counted the way m1_slots.mjs counts them:

    under-floor targets 45
    (target 41.21 px, ink gap 41.21 px, 375/fine)   3
    (target 41.21 px, ink gap 41.21 px, 375/coarse) 36
    (target 41.04 px, ink gap 41.21 px, 375/coarse) 6

Null control: the probe counts 45, the same set the harness counts. A rule that missed targets would print fewer.

Geometry, in viewBox units, from `shared_steps` 375/coarse (dhw lane; 321 px / 900 units; floor 44.5 px = 124.77 units):
- inks: A 102.52-110.77, B 374.88-399.64, C 440.91-449.16, D 515.19-589.47, E 639.00-672.01
- hits: A 77.76+124.77, B 274.88+124.77, C 399.64+115.07 (41.0 px), D 514.71+124.28, E 639.00+124.77

## Why the brief's fix cannot be built as stated

C's target may not cross B's ink end (399.64) or D's ink start (515.19). That span is 115.55 units, which is 41.21 px, less than the 124.77-unit floor. So no layout reaches the floor while keeping both invariants the suite pins:
- `tests/card.mjs` "slotHitExtents ...: every hit target covers its own ink" / "no two hit targets in the lane overlap"
- `tests/card_browser.mjs` "no slot target covers another slot's ink"

Sharing doesn't help either. Between B's ink end and E's ink start there are 239.36 units for the targets of C and D, which need 249.54. Every one of the 45 is this one geometry, repeated over 14 states x 3 languages.

The judge's PERTURB=1 reaches 0 only by keeping overlapping targets. It drops the overlap resolution, so C's target lies over B's and D's inks.

## The options, none taken without a ruling

1. Let a boxed-in target overlap its neighbours' ink, drawn under their targets. The border box measures 44 px, but a pointer still reaches C only in the 41.21 px gap. The metric moves and the behaviour does not. fixer.md step 17 forbids this ("never move a metric by a change that does not improve the code").
2. Draw C's target on top of B's and D's ink edges (about 1.6 px each). C becomes 44 px hittable. A press on the outer edge of B's or D's visible ink then selects C, and D's own target drops to about 42.5 px (519.80 to 639.00 = 119.20 units). That only moves the shortfall onto D. It also requires retiring the two ink invariants above, which is a design change to the lane.
3. Keep the boxed-in layout. Two things are still in scope: give C the whole 41.21 px gap (6 of the 45 sit at 41.04 because D's target starts 0.48 units left of D's ink), and record the residual against F1. An F1 exception is not open to this seat: D4-criteria.md is policy, and the orchestrator ruled against an exception (2026-12-06).
4. Change what is drawn (for example, merge adjacent slots of one lane into one target, or change the 375 px lane scale). That is a design, not a fix in this group's scope.

A ruling is needed on which invariant or criterion gives way. Until then no code is pushed, because each option above changes what a seat must do or moves a metric without the behaviour.

Carry: R11-REINTAKE-card-slot-floor (pending orchestrator or owner ruling on the conflict between D4-criteria F1 and the ink invariants pinned in tests/card.mjs and tests/card_browser.mjs)
