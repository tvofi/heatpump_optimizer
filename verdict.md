Fix review: merge 7f5b19fa51029e15411e32798a23b071a93a16de

First review of #4871, the PR's whole patch. The head replaces 5d4f00ed, as the orchestrator's note says; it merges the batch below (0cef5d1fad, #4842) into the PR head bf91b888b9. "Below" is 0cef5d1fad throughout. No block on code, tests or harness.

RESULT own patch, bf91b888 against main and the new head against the batch below: the same lines, except the offsets and `recorded_at` in `tests/structure_budgets.json`. The merge has no resolution by hand (`git show --remerge-diff` prints none). `optimizer.py` is byte-identical to 5d4f00ed.

## Finders' harnesses, below then head

The four files have the sha1 the body names; `p4_dhw_cert.py` was taken from the finding's `harness_source` field.

RESULT 4450 planned overshoot, K: price -5 at weight 1 0.624 -> 0.285, at weight 5 0.185 -> 0.044; cells breaching 5/6 -> 2/6; flat null 0.000 -> 0.000
RESULT 4586 hold steps per cycle: no write entity 96 -> 0; with one 96 -> 96 and one valve write on both
RESULT 4590 multi-start entries over ten priced days: 56 -> 43; unpriced days unchanged, day by day
RESULT 4570 hot-water days over the bar, of the finder's five: 2 -> 1
RESULT architecture score against the batch below: dS +1.5171, `duplication_copies` 8 -> 7. The body's +1.3570 is against main.

4590: 71 entries were counted at the head under my probe, which repeats each of the 28 memo hits; 71 - 28 = 43, the sum of the body's per-day counts. #4690's prototype patch was not run; the score row above is its metric.

## Mutation proof

- Mine, exact-text edits in private copies, null green: each ceiling term (one zone and two, linear and quadratic), the valve gate, the valve flag, the memo and the received draw's hot water are each killed by the R12 block of `tests/features_plan.py`. The one-zone 0.35x reference start is killed by `tests/optimality.py` (`ev/mutants.txt`).
- The 12 sites the body leaves unpinned, whose two shards ended inconclusive: I drove all 12 with the repository's own generator and all 12 are killed (`ev/unpinned.txt`). `optimizer.py:397 BOOLOP` survives the R12 block, `guard_pins`, `features_model` and `block_duty`, and is killed by `tests/features_plan.py` by a TypeError. Some of the others are also killed by a crash and not a named check.
- The R12 block was run by the repository's block runner pointed at `tests/features_plan.py`, an adaptation of mine (`ev/plan_r12.py`, `ev/plan_block.py`).

## Attacks

- Memo soundness: every memo hit was descended again and compared bit for bit, over the ten priced days, the same days clamped, and all of `tests/features_plan.py`, combi stores included: 28, 28 and 73 hits, 0 differ (`ev/memo_check.txt`). Under the probe three `features_plan` checks that count descents fail, because the probe repeats them; without it the script passes.
- Null for the shared code: 400 seeded cases of the comfort bounds (times absent, short, empty; margins; floors), the pins and the in-band comfort terms give the same digests below and at the head; the over-ceiling digest moves (`ev/null4871.txt`).
- Overshoot no plan can avoid: 24 sunny and dull spring cells. Where the sun alone takes the room over its ceiling the plan does not move. One dull two-zone cell costs 5.5 % more at the head; scored by either tree's objective the head's plan is the better one, there and at two neighbouring price phases (`ev/sunny.txt`, `ev/cell.txt`).
- #4450's rule returns the two branches of `_comfort_terms_batch`, both changed. #4586's seam is the one hold-candidate gate, changed, with the flag parsed in `from_config`.

## Claims

- `env_drift.py --all` against the batch below, Haswell kernel: no unclaimed drift, no stale fixture, 57 scenarios.
- The same run under SkylakeX is red with exactly two unclaimed fixtures, `capacity_tariff` and `valve_storage_small_tank`, as the body discloses. CI's drift step does not pin a kernel, so on an AVX-512 runner this head's gate is red. The body puts the choice of a standing entry to the owner, and I leave it there.

## Findings, none blocking

- Three parts of the memo's key are held by no check of `tests/features_plan.py`: dropping the descent's name, dropping the starts, or sharing one memo across combi fluxes all leave it green. The code is right today, by the memo check above. Each also passes the whole of that script, 372 checks, as its null does (`ev/mutants_memo_key.txt`). They are my edits, not mutants the ledger's generator draws, and `tests/features.py` was not run on them. Carry: #4590
- The hot-water day still over the bar, `one|summer_negative|shoulder`, got further from its best plan: 0.9094 % -> 2.5814 % of an objective near 1.22. The body gives only the count. Carry: dismissed: claimed in `_CERT_CLAIMS` with its refusal
- `from_config` reads `mixing_valve_write_entity` raw, though `EntryConfig` parses that key. Both read an empty slot the same way. Carry: #4710
- Note: design-scope: the approved design builds #4451 and #4658 in this group. The body leaves both out with a measurement and a carry file each, and closes neither. The two readings that led to it were not re-run here.

## Runs on this head

- `tests/guard_pins.py`: ALL 636 GUARD PIN CHECKS PASSED
- `tests/physics_metamorphic.py`: ALL 31 PHYSICS METAMORPHIC ORACLES PASSED
- `tests/features_model.py`: ALL 347 FEATURE CHECKS (MODEL SEAM) PASSED
- `tests/structure.py`: STRUCTURE RATCHET PASSED
- `tests/typing_ruler.py`: ALL 12 typing-ruler source checks PASSED
- `tests/finite_boundary.py`: ALL 140 FINITE BOUNDARY CHECKS PASSED
- `tests/features_actuation.py`: ALL 208 FEATURE CHECKS (ACTUATION SEAM) PASSED
- `tests/features_surface.py`: ALL 863 FEATURE CHECKS (surface) PASSED
- `tests/config_flow_steps.py`: ALL 1048 checks PASSED
- `tests/optimality.py`: ALL 112 OPTIMALITY CHECKS PASSED
- `tests/entities.py`: ALL 3271 ENTITY CHECKS PASSED
- `tests/features_plan.py`: ALL 372 FEATURE CHECKS (PLAN SEAM) PASSED
- `VERSION`, the manifest version and the notes are untouched, and `git merge-tree` against origin/main 6502411cdb is clean.

## Not settled when this was written

- pending-ci: gate. No CI run exists for this stacked head; at bf91b888 the runs were queued or in progress when read.
- Not re-derived: the oracle tables under three kernels and the seeded-descent refusal. `tests/physics_metamorphic.py` passes under Haswell only here.
