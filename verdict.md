Design review: approve df6ea6e2081bfa1d26c8fc3ba91dfc9233914b6a

Reviewer: design-review seat, round 2. Delta review (b45014131152..df6ea6e208) against the five revise points and six carries in design-verdict 2ce5035b, done from a fresh detached worktree at df6ea6e208. Code read at the note's base f2d001c5ba. Owner ruling relayed by the orchestrator: remedy A for point 3 (settle_tail scales up to the 8 h value, and the harness BOUND gates). Seat token count: not reported by the harness.

## The round-1 points, one by one

1. Scoped to the card's entry: resolved. `set_boost` takes an optional `entry_id` and resolves it through `_loaded_coordinators(hass, entry)`. `boost_no_hot_water` is judged for each targeted entry. The card resolves each switch as the twin of its own plan sensor, falling back to `hass.entities` on that sensor's `device_id`, and never scans the whole domain. Checked at the base: `_pin_identity` (entity.py:325-330) gives object ids `heat_pump_optimizer_dhw_boost` and `heat_pump_optimizer_boost_space`, because `ENTITY_FAMILY_OVERRIDES` has no row for either key, so the suffixes the note names are right. Entities carry a `device_info` (entity.py:289). A two-entry case is in the evidence plan.
2. Extension on the server with one start: resolved. `extend` gives `until = max(until, now) + delta`, capped at `start + BOOST_MAX`, with `length = until - start`. `started_at` is published. The card sends `extend: 60` and works out no instant from its own clock.
3. Learner tail: resolved by the owner's remedy A. `settle_tail` continues its own formula up to its 8 h value (12 + 6 ln 4 = 20.32 h). `freeze_end` is re-projected. `space_settle/until`'s `ahead_h` widens to a derived const. The walk gains the 240 and 480 min presses, and its BOUND exits non-zero and gates the handoff and the fix review. The note states that sums of separate presses now get longer tails, as a change of behaviour.
4. Sibling sites: resolved. Each site I named is listed with its disposition (features.py lines checked at f2d001c5ba: 89417, 89595; pump_arbiter.py:1338). The mutation ledger records follow ci-autofix, and the two survivors are triaged by hand.
5. Hot files and const.py: resolved. The list is complete. const.py gains three symbols in at most six lines (1980 + 6 against a limit of 2000, `math` already imported at const.py:4), placed there because store.py reads them. Size L stands.
Carries 1-6: each one is now in the design body and in its own notes.

## Notes for the fixer (carried)

- Remedy A must also cover the unknown sum. `settle_tail(None)` ("a length nobody saw begin owes the full tail", boost.py:90) and the `boosted >= _BOOST_WINDOW` guard (boost.py:95) still return the 12 h tail. Under remedy A the full tail is the cap at `BOOST_MAX` (20.32 h), so a restored live overlay, or a restored global boost mode with an unseen start, is priced at the cap and stays fail-closed. Carry: R11-OWNER-BOOST-DURATION (item 7)
- tests/features.py:89682-89701 pins the old table literally: `{None: 12.0, 120: 12.0, 180: 12.0}` and the sweep's "max == SPACE_SETTLE_TAIL", with every length of 2 h or more on the full tail (89685-89687). Under remedy A these become 180 -> 14.43 h, 480 -> 20.32 h and None -> 20.32 h (item 7). Rewrite them in place as literal values, not a re-derivation of the formula, so the features freeze does not grow. dev/audit/harnesses/boost_tail_mutants.py replaces boost.py lines by their text (line 32 and onward). Update every mutant whose line the design rewrites, and keep its M0 null mutant passing. Carry: R11-OWNER-BOOST-DURATION (item 8)
- `set_boost` schema: "exactly one of `duration` (default 120) or `extend`" is ambiguous when a call gives neither. State the rule (neither means `duration: 120`, as `turn_on` does) and pin it. Carry: R11-OWNER-BOOST-DURATION (item 9)
- The comment beside `configEntryId` (www/heatpump-optimizer-card.js, "the entities carry no device") contradicts the `device_id` fallback. Confirm `hass.entities[id].device_id` in the card.mjs fixture for the fallback arm, and reword the comment if it is stale. Carry: R11-OWNER-BOOST-DURATION (item 10)

## Decisions routed

- decision: orchestrator. Ordering: section 7's "#3984, #3933 and #3872 touch only the translation files" does not match the open PRs. #3984 (cycle-reporting-p2) and #3907 (outside-start-approach) also touch store.py. #3933 (learners-p2) touches store.py, pump_arbiter.py and icons.json, all hot files here. None of them edits the boost rows, the settling tail or the boost seam (diffs read). The overlap is at file level only, so order by the roster's tier.
- decision: orchestrator. Roster the group (size L, the hot files in section 7) and add the after-edge from R11-SEAM-product-text the note proposes.

## Overlap scan, completed

I read every `design/*` ref from origin for boost.py, switch.py, services.py, store.py, settle_tail and the card. Every design hit is merged at base except R11-INTAKE-R10-RESIDUE (no merge found; one mention of services.py, config_flow scope) and r11-seam-cycle-reporting-p2 (PR #3984, file-level only, above). Hits past R11-OWNER-MODE-LEGS: SEAM-actuation-release, SEAM-learners, SEAM-config, SEAM-plant-model, SEAM-cycle-solve, SEAM-comments-production, SEAM-card and PRE-PRODUCT-READS, all merged. No design in flight claims the boost seam.

## Round 3 ruling, on the fixer's BLOCKED.md at handoff-wip 8ba7f09e0a7b

Design review: approve df6ea6e2081bfa1d26c8fc3ba91dfc9233914b6a (BOUND restated)

Ruling: (a). Remedy A stands. The BOUND as written is mis-specified, and the fixer proceeds with remedy A under the bound restated below. This is not the fixer's option (b), and the designer does not revise.

Measured by this seat on one machine, from detached worktrees: the head 8ba7f09e0a7b (`production basecap full none`, with `basecap` = the base's `settle_tail`, capped at 12 h at the window, run through the head's harness) and the base f2d001c5ba, the branch's merge base (`production full none`). `null_no_boost`, every `full` and `none` arm, and the `10x1` and `30x1` production arms are byte-equal between base and head here. The fixer's figures (`null_no_boost` +0.0024) do not reproduce on this machine (+0.0057), as with the BLAS drift in CLAUDE.md rule 3. Any bound must therefore compare arms within one run, never against a stored number.

Why the BOUND as written is void:
- `null_no_boost`, with no boost and no freeze, walks |+0.0057|. That is above the bound |-0.0034| (`press_120x1_full`) that it sets for every other arm, so the gate fails a house that was never boosted.
- The freeze arms carry no boost heat, yet their own walk against `null_no_boost` (S = max_d (freeze_d - null_d)/pre) is -0.0066 to -0.0263 under every policy, base included. The `|worst|` of an arm is dominated by the sample selection a freeze makes, not by boost heat reaching the learner.
- `press_30x1_production` reads -0.0147 at the base too (FAIL there). Remedy A does not reach it: `production` and `basecap` are equal on `10x1` and `30x1` at the head.
- One correction to BLOCKED.md: on this machine remedy A does change `10x4` (production -0.0039 against basecap -0.0034). By the boost day's last press its sums pass two hours.

The restated BOUND, which the harness exits on:
- C(arm, policy) = the largest-magnitude max_d (press_d - freeze_d)/pre over the 03:00 rows from day BOOST_DAYS[0]. It compares the same policy's press and freeze twins, so the sample selection is held fixed and only the boost heat remains.
- For each press arm whose production summary differs from its `basecap` twin (the arms remedy A reaches), |C(arm, production)| must not exceed |C(120x1, full)|.
- An arm equal to its `basecap` twin prints UNCHANGED and is not gated.
- The harness gains the `basecap` policy (the round-10 tail, capped at the window). Its default becomes `production basecap full none`.

Its null control, which exits 1 when blind: |C(120x1, none)| must exceed |C(120x1, full)|. The perturbation: `basecap` on `240x1` must FAIL the same bound.

Head figures (C, policies basecap / full / none / production):
- 10x1: +0.0033 / -0.0013 / +0.0024 / +0.0033 (UNCHANGED)
- 30x1: +0.0055 / -0.0020 / -0.0009 / +0.0055 (UNCHANGED)
- 60x1: -0.0008 / -0.0008 / +0.0148 / +0.0014 (PASS)
- 120x1: -0.0029 / -0.0029 / +0.0578 / -0.0007 (PASS)
- 10x4: -0.0014 / -0.0014 / +0.0179 / -0.0010 (PASS)
- 240x1: -0.0044 / -0.0044 / +0.0567 / +0.0017 (PASS)
- 480x1: -0.0013 / -0.0013 / +0.0318 / -0.0009 (PASS)

The bound is |C(120x1, full)| = 0.0029. The null control sees: 0.0578 > 0.0029. Under the perturbation, `240x1` basecap at 0.0044 FAILs. Remedy A leaks less boost heat than the round-10 cap on every arm it reaches.

Cost, recorded and not gated: remedy A's longer freeze raises the selection walk S on `480x1` from -0.0120 (basecap) to -0.0225 (production), and on `240x1` from -0.0091 to -0.0148. Both stay inside the range the base already shows (`30x1`, -0.0258). That cost comes with the longer tail the owner chose.

- Carry: R11-OWNER-BOOST-DURATION (item 11). Restate `dev/audit/harnesses/boost_press_tail_walk.py`'s BOUND as above: add the `basecap` policy, the C metric, the UNCHANGED rule, the null control and the perturbation; update the docstring. Re-run the restated harness at the handoff head, and have fix review run it at that same head.
- decision: orchestrator. `30x1` (C +0.0055) and `10x1` (+0.0033) exceed 0.0029 under the round-10 formula, at the base as at the head. Neither is this group's scope. Propagate the figures to the learner-robustness stage's brief (finding-propagation.md), not to an issue.
