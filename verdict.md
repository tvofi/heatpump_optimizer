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
