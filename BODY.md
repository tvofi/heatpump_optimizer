Closes the six Round 12 archscore counter blind spots (`R12-ARCHSCORE-COUNTERS`):

- Closes #4675 (`D7-k1-10`): `unread_private_globals` (`tools/audit/archscore/counters.py`) excludes mutation-only receiver loads (subscript stores/deletes, mutator calls, unbound builtin mutators, `operator.setitem`/`delitem`), requires `ast.Load` context on attributes, and checks class-body private bindings with an exact `HA_ENTITY_CLASS_ATTRS` allow-list (the 16 HA entity protocol attribute names in class bodies only).
- Closes #4678 (`D7-k1-13`, `D7-k1-14`, `D7-k1-15`, `D7-k1-16`): `hub_solve_writes` (`tools/audit/archscore/metrics/common.py`, `hub_solve_writes.py`) binds indirect call arguments on non-package calls (`async_add_executor_job`, `run_in_executor`, `partial`), propagates nested `def` parameter roles via `Engine.nested_penv` without changing `pkg.funcs`, models locally constructed package objects (`("inst", cls, binds)`) and container elements (`("elem", role)`), reads `yield`/`yield from` in `Engine._returns` (direct roles for `@contextmanager`/`@asynccontextmanager`), and resolves wrapped callbacks (lambdas, nested defs, `getattr`, local aliases) in `event_roots`.
- Closes #4679 (`D7-k1-18`, `D7-k1-19`, `D7-k1-26`): `untyped_payload_keys` (`tools/audit/archscore/metrics/untyped_payload_keys.py`, plus annotated `__init__` parameter resolution in `common.Pkg.attr_types` for `self._legionella.disinfect.view()`) follows `.copy()`, `copy.copy`/`copy.deepcopy`, `MappingProxyType`, `dict` of pairs, `dict.fromkeys`, `BinOp |`, `BoolOp or`, tuple destructuring, and walrus bindings; fails closed into `dynamic_key_sites` for unfollowed expressions; resolves import aliases (`typing.Any`, `typing_extensions.Any`, `builtins.object`), package re-exports, compound-body and tuple-bound aliases; and harvests `<coord>.data = ...` (following parameter call sites) and `<coord>.async_set_updated_data(...)` against the coordinator payload contract.
- Closes #4680 (`D7-k1-20`, `D7-k1-21`): `family_splits` (`tools/audit/archscore/metrics/family_splits.py`, `tests/entities.py`) moves the six-language `COLLATION` table into `family_splits.py` (imported by `tests/entities.py`), scans every shipped `translations/*.json`, evaluates non-literal `ENTITY_FAMILY_OVERRIDES` spellings (`MappingProxyType`, `dict()`, `dict.fromkeys`, `**` spreads, `|`, module-constant refs), and raises `ValueError` on unreadable or mutated override tables.
- Closes #4681 (`D7-k1-22`, `D7-k1-23`): `unused_boundary_imports` (`tools/audit/archscore/metrics/layering.py`) shares `_dynamic_imports` with `graph()`, charges discarded or unread bound constant-name dynamic boundary imports, and parses string constants only inside annotation positions (`_annotation_nodes`).
- Closes #4682 (`D7-k1-24`, `D7-k1-25`): `card_dead_definitions` (`tools/audit/archscore/metrics/card.py`) computes per-definition token spans via `_def_entries`, counts occurrences outside a definition's own span (excluding self-recursion and self-rescheduling), keeps ES2022 `#name` keys distinct from public names, and recognizes private methods, class-field arrows/functions, and methods after semicolon-less class fields.

Weights (`weights.json`, `weights.sha256`) and calibration (`calibration/expected.json`, `calibration/corpus_vectors.json`) are untouched.

## Head

97dfe76cd757375cee93969f4dfa55a122489d7c

## Mutation proof

Executed with `tools/audit/seat/mutant_run.py --in-place --probe --diff origin/main...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored'`:

- `PROOF tools/audit/archscore/counters.py:325 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/common.py:937 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/family_splits.py:278 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/hub_solve_writes.py:218 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/archscore/metrics/untyped_payload_keys.py:183 LINE_REVERT: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF card_private_member: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF card_span_exclusion: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF layering_dynamic_expr: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF layering_annotation_only: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`
- `PROOF common_yield_arm: killed by tests/arch_score.py, which the diff changed; green on the head and on an inert edit`

Three `LINE_REVERT` probes survived (`common.py:610`, `common.py:640`, `common.py:782`): `common.py:610` (`_role_class`) and `common.py:782` (`getattr` path) are not exercised by `_Holder.apply()` (which uses `callees()` at `common.py:937` and `ev()` `ast.Attribute`), and `common.py:640` (`and not is_cm` on `ast.Return`) is unreached when the planted `@contextmanager` has no `return` value.

## Null control

At base `321b384aaaa8dd2936f530dabf43afe4ca633abe`, the new tests added to `tests/arch_score.py` failed 70 of 181 checks (reproducing every blind spot), and the 14 D7-k1 finder harnesses from `refs/heads/r12pre/find/D7-k1` all reported `HOLE` (and `a2_keepalive_respelled.py` read `unread_private_globals=0` on both respelled registries). At head `97dfe76cd757375cee93969f4dfa55a122489d7c`, `tests/arch_score.py --stored` passes 184/184 checks, and every D7-k1 harness reports `NO-HOLE` with all seen spellings flat (`1`).

On today's tree, `unread_private_globals` moves `0 -> 4` (four real unread-in-production class-body telemetry attributes on `ThermalModel`: `_step_dhw_refused`, `_step_dhw_floor_injected`, `_step_dhw_draw_kw`, `_step_house`, read only in tests) and `shared_inplace_writes` moves `1 -> 3` (`draw_range.py:998` mutates `_accuracy.draw.floor_kw` and `_accuracy.draw.floor_since`, newly visible through annotated `__init__` parameter resolution in `Pkg.attr_types`). The six other headline/tripwire metrics (`card_dead_definitions`, `family_orphan_overrides`, `family_splits`, `hub_solve_writes`, `untyped_payload_keys`, `unused_boundary_imports`) remain `0`.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/arch_score.py --stored` -> `ALL 184 ARCHITECTURE SCORE CHECKS PASSED` (base before fixes with the new tests: 70 of 181 failed; two fixture typos corrected afterward plus 3 `HA_ENTITY_CLASS_ATTRS` checks added)
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py` -> `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main HEAD` -> `Architecture score: dS +0.0000 NULL`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/vector.py .` (base `321b384aaaa8`) -> `card_dead_definitions=0`, `family_orphan_overrides=0`, `family_splits=0`, `hub_solve_writes=0`, `layer_violations=2`, `shared_inplace_writes=1`, `unread_private_globals=0`, `untyped_payload_keys=0`, `unused_boundary_imports=0`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/vector.py .` (head `97dfe76cd757`, after `HA_ENTITY_CLASS_ATTRS` tightening) -> `card_dead_definitions=0`, `family_orphan_overrides=0`, `family_splits=0`, `hub_solve_writes=0`, `layer_violations=2`, `shared_inplace_writes=3`, `unread_private_globals=4`, `untyped_payload_keys=0`, `unused_boundary_imports=0`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/calibrate.py --jobs 4 --only ...` -> 48/48 affected planted and red-team calibration cases match `expected.json` (16/16 planted batch A, 13/13 planted batch B, 10/10 red-team batch C1, 9/9 red-team batch C2; 0 drift)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 321b384aaaa8 (a data-file read is not seen)`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-archscore-counters --commits HEAD --over refs/remotes/origin/main` -> `REF_PRIVACY OK`
- Full `tests/arch_score.py` and full `tests/entities.py` exceeded the 600 s command ceiling on this 4-CPU runner (`tests/entities.py` passed every family and collation check at lines 1664-1770 with zero `FAIL` lines in its first 1866+ lines before timing out under concurrent load); CI executes both in full.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
