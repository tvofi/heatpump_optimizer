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
- Repair round 3 reads the arguments that decide what a release call releases. An `async_cycle` is the error retry only where its `off` can be true and the stale release only where its `stale` can be true on a stale plan; an `async_mode_change` counts only where it can be the change into `MODE_OFF`. `Package.supplied` gives each argument its truth through constants, locals, guards, defaults and the callers' own arguments; one nothing decides counts as set. The other two triggers have no such argument: `async_expire` takes none, and `async_unload`'s `final` only chooses whether a `keeps` release is deferred to `async_expire`, which is required beside it. The clean plant's own cycle passed a literal `off=False`; it now passes a live flag.
- Alternatives considered: a check for the literal `False` at the call (the reviewer's sketch) was rejected, because the same False through a constant, a local or a helper's parameter would still count. Renaming or hiding a standalone self-test flag inside `operation_runner.py` to evade `selftest_wiring.py` was rejected; wiring `operation_runner.self_test()` into `product_reads.py --self-test` keeps CI executing every control without editing `.github/workflows/*`. Modifying round-11's `operation.tsv` in place was rejected because `dev/audit/yardstick/` records cite it verbatim.

## Head

`55a4c0b4c6172ca0098132a998f7359ded72ab2b`, merge base `d7de0b05fb22349f9b7c58a4119450266cc92116`, measured 2026-12-23 UTC.

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --spec mutants.json --cmd 'python3 -I tools/audit/product_reads.py --self-test'`

```
PROOF lifecycle-expansion: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF passed-key-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF exit-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF live-path-ignored: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF R-dead-ref-counts: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF unread-sibling: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF trigger-unrooted: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF rollback-is-release: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF enum-unchecked: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF R-reg-stale-ignored: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF off-is-error-exit: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF taint-after-assignment: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF R-retries-true: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF R-unhandled-keyword: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF off-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF stale-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF mode-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF old-mode-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF caller-arguments-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF guarded-call-counts: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF default-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF shadow-ignored: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF off-on-stale-unread: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
```

The first group is the earlier rounds' predicates and the reviewer's own; from `off-unread` on, each removes one predicate of this round.

Every other drawn mutant of the changed code, outside the self-test bodies and the command line, was run against the self-tests: 830 of `operation_runner.py` with 34 survivors and 4 that never end, 99 of `product_reads.py` with 5. `## Unpinned sites` names each survivor.

The reviewer's round-2 probes, run with `operation_runner.audit_repo` on temporary copies of the live tree, at `2e6ed66cae` (the verdict's figures) and at this head:

| edit to the live copy | gaps before | gaps after |
|---|---|---|
| none (control) | 12 | 12 |
| the coordinator's `off_restore.async_cycle` call made an unrelated one | 12 | 44 |
| its `stale` the literal `False` | 12 | 24 |
| its `off` and `stale` both the literal `False` | 12 | 44 |
| only the cooling call in `supply_hold.cycle_pass` removed | 12 | 12 |
| both calls removed | 44 | 44 |

Same instrument, at this head only: its `off` the literal `False` reads 32, its `stale` negated reads 24, and `async_set_mode` passing the constant `"auto"` as the new mode reads 52.

## Unpinned sites

Drawn mutants that survive `python3 -I tools/audit/product_reads.py --self-test`, by line at the measured head. All are `tools/` sites, which `mutation-autofix` does not reach; each is dispositioned here, none is triaged.

`tools/audit/operation_runner.py`:

| line, operator | why no arm moves |
|---|---|
| 51 `CALL_DEL`, `CONST_SWAP` | the `sys.path` line: `product_reads.py`, which runs the self-test, has already put the directory there |
| 56 `CONST_SWAP`; 404 `CONST_SWAP` | equivalent: `census.PKG` has one `/`, so a split or rsplit limit of 2 returns the same first and last part |
| 365, 366 `STMT_DEL` | type aliases read only by annotations, which are never evaluated |
| 436 `GUARD_OFF` | what the guard skips (a store, a call node) resolves to no function, or repeats an edge its own name already gave |
| 498 `CMP_BOUND`, `CONST_SWAP`; 537 the same two; 590 `CONST_SWAP`; 622 `CMP_BOUND`, `CONST_SWAP` | recursion bounds of eight, one step either way; no import, base-class or constant chain in the tree or the plants is that long |
| 646 `CMP_BOUND`, `CONST_SWAP`; 672 the same two; 676 `CONST_SWAP` | the four-caller bound on following an argument; past it the argument is unknown |
| 523, 542, 578, 828 `RETURN_DEL` | equivalent: a `return None` whose fall-through returns None |
| 836, 871, 897, 907 `RETURN_DEL` | equivalent to their callers: a `return False` whose fall-through is None, read only for its truth |
| 610 `RETURN_DEL` | a constant chain longer than eight would read as None instead of unknown; no such chain exists |
| 566 `CONST_SWAP` | an attribute of a function: with the guard gone the lookup finds a nested function of that name or nothing, and no code reads one that way |
| 771 `STMT_DEL` | equivalent: `Flow.walk` sets `untracked` before the walk starts |
| 974 `CMP_BOUND`, `CONST_SWAP` | two nodes of equal depth on one line are in the same function; every real depth is above both sentinels |
| 1044 `GUARD_OFF` | a function's nested functions hold no `self.owned` of their own |
| 1210 `CONST_SWAP` | equivalent: `releases_on_stale=True` already satisfies the stale exit |

A chain past those bounds counts as unknown, and an unknown argument counts as set: a release call five callers away from a constant False is still taken as a release.

`tools/audit/product_reads.py`:

| line, operator | why no arm moves |
|---|---|
| 362 `LINE_REVERT` | the base's argument handoff: only the full-size symbol map exceeds the argument limit the temp file avoids |
| 416 `CONST_SWAP` | equivalent: the first field is the same under a split limit of 2 |
| 418 `RETURN_DEL`, `CONST_SWAP` | a ledger with no row at all, which has nothing to read in either mode |
| 459 `CMP_BOUND` | equivalent: an operation event and a check have distinct `seq` values |

## Null control

- The clean planted tree has zero findings over all 6 states and every actuator record reads `pass`.
- Each planted defect has its control in the same self-test: 8 ways to skip a write on a stale plan are reported with `stale=False` and quiet with `stale=True`; 5 calls the guard does not skip (the unconditional call after `stale = _plan_let_go(self)` first), a namesake in another module and a writer an unguarded call also reaches are quiet with `stale=False`; both passed keys registered, a self-owned hold with its caller, and lazily imported releases are quiet.
- A cooling-only cycle planted beside the real one changes nothing; planted as the only cycle, it leaves the retry, the post-upgrade and the stale exits missing. A call whose arguments nothing decides (`self.x`, a `*` or `**` unpacking, a name another function rebinds) keeps its exits.
- The unmodified live tree reports only `heat_curve` (12 cells), which are genuine and stay reported.
- Refactor invariance: shifting all lines by +50 (runner) and +40 (`FAKE_ARBITER`) keeps the symbol keys and the `moved` verdicts, while the legacy `file:line` row exits 2 (`REFUSE`).
- `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round11/product-reads/operation.tsv --repo . --jobs 1`: exit 2 (`REFUSE`). The same rows through `operation_runner.py migrate --format tsv`: exit 0, `RESULT read=operation universe=204 examined=2 moved=4 reached=1`.

## Figures

- `python3 -I tools/audit/product_reads.py --self-test`: `SELF-TEST passed (633 arms)` (rc=0)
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
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: rc=0; `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3254 ENTITY CHECKS PASSED` (rc=0; started one commit before this head, whose delta is two self-test arms)
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (rc=0)

- Seed ledger rows changed by the re-derivation: one symbol of 34, `pump_arbiter::_write`. Its 6 rows gain the owner `off_restore:pump_arbiter_space` (it writes every slot, and `_held_back` arms that key for the set-point slot), and its `idle`, `partial`, `boost` and `dhw_only` rows go from `gap` to `pass` (the stale taint came through `_lead_mode`; `pump_arbiter.apply` still reaches the write on a stale plan). The other 198 rows are byte-identical. Round 3 re-derives the ledger byte-identical.
- Input domains enumerated by the self-test: 37 reference shapes for the resolver, 13 call shapes for an argument's value, 90 statement shapes for the stale walk, 15 bad ledger values and one record per missing required field. Round 3 adds, for a release call's arguments: 33 `async_cycle` argument forms, 6 handed through a helper, 13 scopes that can bind the argument's name and 13 `async_mode_change` forms.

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


