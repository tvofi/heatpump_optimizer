Replaces fragile `file:line` keys in `operation.tsv` with refactor-stable `(module, qualname, state)` symbol records and adds an automated hold/release runner across `{idle, partial, boost, dhw_only, post_upgrade, error_exit}`, preserving `dev/audit/rounds/round11/product-reads/operation.tsv` intact as the round-11 baseline.

- Adds `tools/audit/operation_runner.py` (reusing `tools/audit/enumerate.py` for AST traversal and `READ_ONLY_DOMAINS`): JSON Schema (`schema`), AST discovery (`scan`), hold/release verification over the 6 states (`run`), legacy `file:line` migration shim (`migrate`), seed generator (`write-seed`), and ledger validator (`verify`). Self-check controls run inside `tools/audit/product_reads.py --self-test` (already wired in `.github/workflows/governance.yml`), so `.github/workflows/*` is untouched and `selftest_wiring.py --check` stays clean.
- Updates `tools/audit/product_reads.py`: records `(module, qualname)` symbols alongside `file:line` sites, passes `_launch` specs via a temp JSON file (avoiding `E2BIG` on the full-repo symbol map), accepts symbol-keyed TSV rows (`<kind> <module>::<qualname>[ domain=<d>] | <state>\t<script>::<check>`) beside legacy rows, and runs `operation_runner.self_test()` plus symbol-mode refactor-invariance arms.
- Generates `dev/audit/rounds/round12/product-reads/operation-symbols.json` (all discovered symbols x 6 lifecycle states, migrating all 12 rows and legacy metadata from `dev/audit/rounds/round11/product-reads/operation.tsv`).
- Places `tools/audit/operation_runner.py` in `tests/layout.json`, indexes it in `tools/audit/seat/INSTRUMENTS.md` with `tools/audit/seat/instruments/operation_runner.py.md` (and notes symbol-mode in `product_reads.py.md`), and adds `tools/audit/operation_runner.py` to `tests/closures.json` `inert_reads.tests/class_ratchet.py` via `ci_predict.py --apply-inert`.
- Repair round 2 replaces the runner's short-name matching with references resolved to `(module, qualname)` (`Package`) and a statement-order walk of what a stale plan skips (`Flow`). The breadth-first search, its two unreachable fields, the global `mentions off_restore` test and the `shutdown`-in-the-name test are deleted, not patched.
- What each blocking finding got:
  1. `product_reads.py`: the lifecycle expansion has a case for every state against the pass states that hold, do not hold and are unread; an `off` duty reads `idle`, not `error_exit`; one unread sibling token makes the state unread; `LIFECYCLE_TO_TOKENS` is now the inverse of `LEGACY_STATE_MAP`, so the two cannot disagree.
  2. `operation_runner.py`: an `async_arm` key passed as a parameter is read from every caller and each key is checked (`unresolved_arm_key` when no caller settles it); a method that acquires is never a release, and a release needs a live caller resolved to that class; every `HoldSpec` field is planted, and one with no planted state fails the self-test; a release trigger must resolve to `off_restore`, and the unload and remove ones must be reached from the entry point Home Assistant calls; `verify` checks the whole of `schema()`, refusing a keyword it does not implement.
  3. `operation_runner.py`: a hold is stale-gated when a stale plan skips every way the cycle reaches its writer. `pump_arbiter` is reached by the unguarded `pump_arbiter.apply`, so its 8 findings go; the 12 `heat_curve` ones stay.
  The two notes are fixed: `build_symbol_map` takes the innermost function on a line, and a legacy state token in a symbol-keyed ledger is refused.
- Alternatives considered: renaming or hiding a standalone self-test flag inside `operation_runner.py` to evade `selftest_wiring.py` was rejected; wiring `operation_runner.self_test()` into `product_reads.py --self-test` keeps CI executing every control without editing `.github/workflows/*`. Modifying round-11's `operation.tsv` in place was rejected because `dev/audit/yardstick/` records cite it verbatim.

## Head

`cec29e4f47dd2828ae1d26d6a39fb01326b718bc`, merge base `d7de0b05fb22349f9b7c58a4119450266cc92116`, measured 2026-12-23 UTC.

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --spec mutants.json --cmd 'python3 -I tools/audit/product_reads.py --self-test'`

```
PROOF lifecycle-expansion: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF unread-sibling: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF off-is-error-exit: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF passed-key-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF rollback-is-release: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF trigger-unrooted: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF exit-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF enum-unchecked: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF taint-after-assignment: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF live-path-ignored: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
```

`lifecycle-expansion` is the reviewer's surviving mutant (`if False and symbol_mode and tok in LIFECYCLE_TOKENS:`); it now fails on the lifecycle cases, not on a `TypeError`. Each other entry removes one of this round's predicates.

Every other drawn mutant of the changed code outside the self-test bodies and the command line was run once against the self-tests: 756 of `operation_runner.py` with 33 survivors, 101 of `product_reads.py` with 5. They are recursion bounds one step either way, a `return None` or `return False` whose fall-through is as false, the type aliases, the `sys.path` line under `-I`, a guard before a branch that yields nothing for what it lets through, and `product_reads.py`'s temp-file handoff, which only the full-size symbol map needs.

The reviewer's probes, run against temporary copies of the live tree and of the planted one, before (`4ec7b9e145`) and after:

| probe | before | after |
|---|---|---|
| `_register(SPACE, ...)` removed from `circulation.py` | no finding | `unregistered_hold` for `circulation_space` |
| both `switch.release(...)` calls removed from `legionella.py` | no finding | `disinfection` reported |
| unrelated `Other().async_unload()` and `Other().async_expire()` as the only releases | no finding | reported |
| `owned.remove` only after a `return` in `turn_on` | the release counted | `error_exit_no_retry`, `missing_mode_off_release`, `post_upgrade_unreleased` |
| unconditional call after `stale = _plan_let_go(self)` | 4 false findings | none |
| `verdict`, `classification`, `release_paths` bogus | accepted | refused |
| the boost-end and dhw-end fields | read by no finding | deleted |
| `off` duty as `error_exit`; `dhw_only`, `post_upgrade` beside an unread token | held; not held | not held; unread |
| one-line `async def` in `build_symbol_map` | `<module>` | the function |

## Null control

- The clean planted tree has zero findings over all 6 states and every actuator record reads `pass`.
- Each planted defect has its control in the same self-test: 8 ways to skip a write on a stale plan are reported with `stale=False` and quiet with `stale=True`; 5 calls the guard does not skip (the unconditional call after `stale = _plan_let_go(self)` first), a namesake in another module and a writer an unguarded call also reaches are quiet with `stale=False`; both passed keys registered, a self-owned hold with its caller, and lazily imported releases are quiet.
- The unmodified live tree reports only `heat_curve` (12 cells), which are genuine and stay reported.
- Refactor invariance: shifting all lines by +50 (runner) and +40 (`FAKE_ARBITER`) keeps the symbol keys and the `moved` verdicts, while the legacy `file:line` row exits 2 (`REFUSE`).
- `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1`: exit 2 (`REFUSE`). The same rows through `operation_runner.py migrate --format tsv`: exit 0, `RESULT read=operation universe=204 examined=2 moved=4 reached=1`, as before this round.

## Figures

- `python3 -I tools/audit/product_reads.py --self-test`: `SELF-TEST passed (563 arms)` (rc=0)
- `python3 -I tools/audit/operation_runner.py scan --repo .`: `SCAN sites=34 call_sites=49 holds=9 self_owned=1` (matches `python3 -I tools/audit/enumerate.py d16-writes | wc -l` = 49)
- `python3 -I tools/audit/operation_runner.py write-seed --repo . --legacy dev/audit/rounds/round11/product-reads/operation.tsv --out dev/audit/rounds/round12/product-reads/operation-symbols.json`: `WROTE dev/audit/rounds/round12/product-reads/operation-symbols.json records=204 migrated_legacy_rows=12`
- `python3 -I tools/audit/operation_runner.py verify --ledger dev/audit/rounds/round12/product-reads/operation-symbols.json --repo .`: `VERIFIED dev/audit/rounds/round12/product-reads/operation-symbols.json sites=34` (rc=0)
- `python3 -I tools/audit/operation_runner.py run --repo . --ledger dev/audit/rounds/round12/product-reads/operation-symbols.json`: `RESULT runner=operation sites=34 call_sites=49 cells=204 gaps=12` (rc=1; live stale-plan findings recorded under `## Forward-carry`)
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `selftest_wiring: 174 self-testing, 174 wired, 0 unwired` and `selftest_wiring: 0 index gap(s)` (rc=0)
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (rc=0)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc=0)
- `python3 -I tests/layout.py --guard --base d7de0b05fb22349f9b7c58a4119450266cc92116`: `layout: GUARD: 0 refusal(s) against d7de0b05fb22` (rc=0)
- `python3 tests/closure.py select --diff d7de0b05fb22349f9b7c58a4119450266cc92116`: `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`, `tests/layout.py`)
- `python3 -I tools/pr/ci_predict.py --base d7de0b05fb22349f9b7c58a4119450266cc92116`: `CI PREDICT: no closures, fast, governance or instrument red predicted against d7de0b05fb22` (rc=0)
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (rc=0)

- Seed ledger rows changed by the re-derivation: one symbol of 34, `pump_arbiter::_write`. Its 6 rows gain the owner `off_restore:pump_arbiter_space` (it writes every slot, and `_held_back` arms that key for the set-point slot), and its `idle`, `partial`, `boost` and `dhw_only` rows go from `gap` to `pass` (the stale taint came through `_lead_mode`; `pump_arbiter.apply` still reaches the write on a stale plan). The other 198 rows are byte-identical.
- Input domains enumerated by the self-test: 37 reference shapes for the resolver, 13 call shapes for an argument's value, 90 statement shapes for the stale walk, 15 bad ledger values and one record per missing required field.

## Red checks

none

## Forward-carry

- `custom_components/heatpump_optimizer/heat_curve.py` (`CONSUMER` `"heat_curve_displace"` and `MQTT_CONSUMER` `"heat_curve_mqtt"`) register with default `stale=False`, while `coordinator.py` `async_publish_current_action` returns early on `_space_let_go(self)` (`_plan_let_go` or cooling), so `off_restore.async_cycle` does not release either on a stale plan (flagged by `operation_runner.py run --repo .` as `stale_unreleased_hold` for `heat_curve::publish`, `heat_curve::write_displace`, and `heat_curve::_write_persistent_target`). Carry: dismissed: live owner `R12-SEAM-actuation-release` (lists #3749) exists on `handoff/audit-r12-roster` (`cb35fa51d019`), not yet in `wave-r11-groups.json` on `origin/main` (all r11 groups are `done`); routed there without mutating production in this PR.
- `custom_components/heatpump_optimizer/assistant_flow.py` `async_answer_from_ai_task` calls `ai_task.generate_data` with `return_response=True` (no actuator write) but is emitted by `tools/audit/enumerate.py d16-writes` as `write ... domain=?` because `AI_TASK_DOMAIN` is a module constant rather than a literal in `READ_ONLY_DOMAINS`; `operation_runner.py` classifies it `non_actuator`. Carry: dismissed: live owner `R12-EVAL-D16` exists on `handoff/audit-r12-roster` (`cb35fa51d019`), not yet in `wave-r11-groups.json` on `origin/main`.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

