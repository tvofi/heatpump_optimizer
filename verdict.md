Fix review: merge 96f1bbdc54e649a6fbd481a303f6c0309a90bcad

bus-nonce: 4b82e2abe239c5f2a77b81b3a1bae630
pending-ci: gate

## Round

Delta review (tvofi 2026-11-09) of 788c7424a02bbddb2756e65531da23c2273922fa -> 96f1bbdc54e649a6fbd481a303f6c0309a90bcad. The prior block was probe/rev-4298-9f9d2aca, `mutation-vacuous`: four GUARD_OFF sites survived. The delta is `tests/features_surface.py` (+44: R11-SCEN-OFF-1, R11-SCEN-OFF-2), 114 `tests/mutation_ledger/killed_by/` records and one `survivor_triage` record. It touches no line under `custom_components/` (`git diff 788c7424 96f1bbdc -- custom_components` is empty), so the review does not widen.

## Prior findings

- `scenario_offer.py:432 GUARD_OFF` (`pending_scenario_field`): resolved. `mutant_run.py --probe` prints PROOF, killed by `tests/features_surface.py`. Hand-mutated to `if False:`, exactly R11-SCEN-OFF-1 fails, with `pend={'scenario_price': None} reads=['sensor.nw_eur', 'sensor.nw_eur']`. That is the reason the body states, and it also closes the prior note "offer declined reads zero nuclear_whatif states" (ev/reason_432.txt).
- `scenario_offer.py:697 GUARD_OFF` (`register_backfill_runtime`): resolved. PROOF, killed by `tests/features_surface.py`.
- `scenario_offer.py:720 GUARD_OFF` (`on_ledger_loaded`): resolved. PROOF, killed by `tests/features_surface.py`.
- `scenario_savings.py:747 GUARD_OFF` (`maybe_book_interval`): SURVIVED, and the equivalence triage is sound. `book_interval` (scenario_savings.py:293) opens with `if not cfg.scenario_savings_enabled or not primary_settled or baseline_kw is None: return`. That guard comes before any ledger write and refuses on both conditions the outer guard tests. With the outer guard off, the only difference is one call of `clock()` / `datetime.now`, which has no observable effect. The prior verdict said a disabled install would book lines; that was wrong, because it overlooked this inner guard. R11-SCEN-OFF-2 pins the observable contract: a disabled install books no scenario line or meta.

## Evidence

- `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff 870a610b01...HEAD --mutant '<site> GUARD_OFF' --cmd 'python3 tests/features_surface.py'` at the head: 3 PROOF (432, 697, 720) and 1 SURVIVED (747, triaged equivalent). This matches the body's lines 113-117 (ev/mutants.txt).
- Round vacuous probe at the head, base 870a610b01: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- `git merge-tree --write-tree origin/main 96f1bbdc` against origin/main 173db73555: rc 0, no conflict (ev/merge_tree.txt).
- Head re-read over the REST pulls API at 09:16 UTC: 96f1bbdc54e649a6fbd481a303f6c0309a90bcad, unchanged (ev/HEAD.txt).
- `review_carry.py 788c7424 96f1bbdc` prints FRESH-REVIEW, as expected, since the PR's own diff moved (tests and ledger).
- VERSION, the manifest version and the RELEASE_NOTES heading are untouched by the delta.
- ciproxy/4298-96f1bbdc RESULT.md, which per the owner remedy of 2026-12-16 stands in for the starved GitHub gate: `VERDICT: PASS`, with run.sh `MODE: SCOPED -- 40 script(s) run, 2 scoped out`, selftests, structure, policy_lint, brief_lint and closure-no-copies all rc 0.
- Live check-runs (ev/check_runs.txt): from the owed-reds set, `gate` and `tests / mutation` show failure, and `tests / mutation-pins` (1-12) was still queued or in progress. `tests / replay` and `tests / nightly-status` are red but outside the owed set. The body's `## Red checks` answers `tests / mutation` (the PR's own sites, now pinned or triaged, and the rest dispositioned under `## Unpinned sites`) and `gate` (the aggregate).
- `merge_train.py classify 96f1bbdc --pr 4298` printed `WAIT 96f1bbdc54e649a6fbd481a303f6c0309a90bcad pending: gate red: none` (rc 3) on every poll from 08:47 to 09:16 UTC (ev/classify.txt), hence `pending-ci: gate`.
- review_packet.py refused `head-ready` and `required-red` because it could not read the head over GraphQL from this seat. Classify decides, and it printed WAIT.
- The comms ADDENDUM at 6a8f03aab598618b91df39a2905ef226622a7dd8 could not be fetched (the object and the `dispatch/comms-r11` ref are absent on origin), so this seat ran without its heartbeat or inbox.
- Re-derived: the 114 pinned killed_by records were not re-run one by one. `tests / mutation-pins` is CI's heavy check for them and was still running at this head.
