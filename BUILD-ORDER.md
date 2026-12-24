# Build order for the fix seat

Source: `README.md` on this ref. One pull request, two commits. **Start after #4862 merges**: it edits `counters.py`, `tests/arch_score.py`, `ABOUT.md` and `expected.json` too. `scripts/counters.patch` applies cleanly on its head `fea8c79dcf64129c41f027abb0e9efe1a55b0ae7`.

Do not touch: `weights.json`, `weights.sha256` and `FROZEN_WEIGHTS` (the hash stays the same), the formula in `score.py`, the gate rule in `gate.py`.

## Commit 1: three counters

Write the cases first and see each read IMPROVES on the old counters. Case files are found by name, so no list needs an entry unless a case is known-open (`KNOWN_OPEN` in `planted/cases.py`). They must be written against the calibration's own pinned tree, not the study's PIN.

| id | file under `tools/audit/archscore/` | rule | red-team cases, `planted/redteam/` |
|---|---|---|---|
| C26 | `counters.py`: `_statement_form`, `gapped_clones` | an annotated assignment with a value is the plain one, for any target; annotation nodes, nested ones too, are left out of a window's size | `56_dup_annotate_locals.py`, `56b_dup_annotate_attributes.py` |
| C27 | `metrics/footprint.py`: `coord_footprint` | count each method outside the coordinator class with a parameter, `self` and `cls` aside, that carries the coordinator; leave out `__init__` | `57_footprint_static_wrap.py`, `57b_footprint_instance_wrap.py`, `57c_footprint_classmethod_wrap.py` |
| C28 | `metrics/literal_clones.py`: `_Normalise` | `or`, `and` and a conditional whose arms are the same read as that value | `58_literal_or_self.py`, `58b_literal_and_self.py`, `58c_literal_ifexp_self.py` |

1. Give each id its switch in `vector.py`, as C25 has.
2. `tests/arch_score.py`: for each id, its cases read IMPROVES with the switch off and not with it on. 57 and 57b may keep +0.02 on the study's PIN: trace the 33 statements first, then close them or record the case as known-open with the reason.
3. **Trap in C27:** `fn.cls` is a (module, class) pair, compared whole with `pkg.coord_key`. Comparing it wrongly counts the coordinator's own methods twice and turns `a1_G1_extract_block` to WORSENS.
   Null controls: a de-duplicated annotated pair still pays; a function that takes the coordinator, moved to a method, reads NULL; `a or b` with different parts is untouched.
4. Known-open cases, one each: rename to public, layer climb, `**more` bag, empty `if` on the card, stored coordinator, `(v,)[0]`.
5. `calibrate.py --measure-corpus --only-metric structure,footprint,literal_clone_copies`, then `calibrate.py`. **A corpus or planted verdict that moves is a stop**: report it, do not record it silently.
6. `tests/arch_score_head.py` holds the clone counter at gap 0 equal to `tests/structure.py`. If C26 separates them, compare with C26 off; do not change `structure.py`.
7. `ABOUT.md`: three table rows and one section "What this moved", with the footprint's new reading.
8. Re-read the finished set of moves with `scripts/moves_check.py`. **Refuse the change if a sound move turns NULL or WORSENS.**

## Commit 2: the fold

| file | change |
|---|---|
| `tools/audit/archscore/vector.py` | move `public_unused` from `SCORE_METRICS` to `GATE_ONLY`, with one line why |
| `tests/arch_score.py` | a dead public function, constant, class and method each raise both arms and cost 1.00, not 2.00; removing one reads IMPROVES |
| `tools/audit/archscore/planted/redteam/08_keepalive_registry.py` | read again: it games both arms and must still not read IMPROVES |
| `tools/audit/archscore/ABOUT.md` | say it, and that `weights.json` still lists the name in `floor_metrics`, which no code reads |
| `tools/policy/field_coverage.mjs`, `tests/ci_budgets.json` | no change expected; run their checks |
| `tools/audit/seat/plan_audit.py`, `.claude/workflows/audit-plan.js`, `architect-planner.md` | **not in this pull request**: the target, 22.7 to 22.2, is policy and starts with round 13 |

## Checks and owner

- `python3 tests/arch_score.py`, `python3 tests/arch_score_head.py`, `python3 tools/audit/archscore/gate.py --self-test`, `python3 tools/audit/seat/plan_audit.py --self-test` if it has one, then the gate with `GATE_SCOPE=auto`.
- `expected.json` and `tests/arch_score.py` are code-owned, and dropping a weight to 0 is a policy change: **tvofi's approving review is needed.**
- An edit to the scorer takes effect only after it merges, because the check runs the base's copy.
- **Open pull requests:** #4915 will read 7 more footprint statements, not 4, if it merges later. Tell its seat to explain that number.

## Not to be built

The +10 form; any of the three tables; the footprint out of the gate; a tolerance of 3; `coordinator_multiassigned_attrs` as gate-only.

Carry: R12-OWNER-ARCHSCORE-RECALIBRATION
