STATUS: FINAL

# R12 pre-intake verifier: D14, lens 1 of 3 (V1 reproduce: verifier.md step 1, step 3 and the perturbation)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, with one detached worktree per verifier group.
Input: `r12pre/find/D14-k1` (17 findings), `-k2` (25) and `-k3` (2), 44 in all. Security or privacy findings dropped: 0.

For each finding, the verifier re-ran the finder's harness as its `harness` field states, applied the finding's own perturbation and ran its null control. It then attacked the method for contention, gate mode, grid artefacts, the null control, reach in real Home Assistant, and severity.
- k1 harnesses came from the find branch's `harnesses/` directory.
- k2 harnesses came from the `harness_source` embedded in findings.jsonl, materialised at the stated paths.
- k3's harness came from its committed `dev/audit/rounds/round12/D14/k3/`.

Every metric is a count, so CPU contention cannot move it (load1 0.9–3.8, 4 cores). The one timing reading (k1-16, probe `report_cpu_ms`) is provisional.

## Totals
42 confirm, 2 refute (both go to the judge), 0 void, 0 unresolved. Severity was lowered on 3 findings: k1-12, k2-B1 and k3-1.

## Verdicts
| id | verdict | severity finder -> verifier | re-run / perturbation / null |
|---|---|---|---|
| D14-k1-1 | confirm | low -> low | seams=15 instances=5; carry perturbation gives 4; null 0. Probe: approved at the reviewed head 1, after a diff-identical move 0. The exact-head rule is stated intent (policy_gate docstring, CLAUDE.md rule 2), so the change is an owner decision |
| D14-k1-2 | confirm | low -> low | 3558 of 32442; perturbation gives 3559; null 0. comment_ratchet refuses a 45-word comment in the package and passes it in tools/ |
| D14-k1-3 | confirm | low -> low | 7 of 7; fixing fi.json gives 6, a bare `0 C` gives 8; null 0 |
| D14-k1-4 | confirm | medium -> medium | 1 of 21; the fix gives 0 and the probe updates go 1 -> 2; null 0. The real HA Debouncer drops the request too; the window is narrow (a debouncer-started refresh, with the follower await suspending) |
| D14-k1-5 | confirm | low -> low | 3 of 3109; removing one copy gives 2; null 0; structure.py's duplication_copies=3 are other clone classes |
| D14-k1-6 | confirm | low -> low | 1 of 1919; planted return gives 2; null 0. The one instance is under dev/archive (INERT, never run) |
| D14-k1-7 | confirm | medium -> medium | seams=3 instances=2; one-line fix gives 1. Comparing the baseline lexer with a fixed copy, 31 of 314 tracked JS/shell files get wrong comment line numbers in the D5 ledger |
| D14-k1-8 | confirm | medium -> medium | instances 1 -> 0; probe cost_month 1/36/71 on the 1st, 67 on the 15th, against a true 72 |
| D14-k1-9 | confirm | medium -> medium | seams=7 instances=1 -> 0; the count also clears when recarry_verdict is made never to skip |
| D14-k1-10 | confirm | medium -> medium | coordinator collected 0 -> 1 with the fix; pinned coordinators grow 1/3/5 over 1/3/5 reloads, 0 with the fix. Real CPython weak-key semantics, not stub-only |
| D14-k1-11 | confirm | low -> low | seams=82 instances=16 -> 6. The finder's probe bypasses the store read tracking (it prints 1.0 even with the fix); a corrected probe shows the refit lost in memory and on disk while the action returns True |
| D14-k1-12 | confirm | medium -> low | seams=14 instances=4 -> 0; exposure 24 of 40 release intervals. The oracle ignores `claims-for:`, so the 4 instances measure disagreement with a pinned rule (entities.py:27221, claim-files.md:19); the cost is one hand resolution |
| D14-k1-13 | confirm | low -> low | seams=170 instances=1 -> 0 (re-introduced gives 2); null 0; the effect is the browser's invalid state only |
| D14-k1-14 | refute | medium -> medium | seams=269 instances=56 reproduces; store.py:945 change gives 55, probe WARNING records 0 -> 5; null 0. The count is overstated: of the 12 no-record handlers, at least 9 are deliberate fallbacks or return a code (config_flow:438, process_worker:25/40/74, debugger:239/545, scenario_offer:136, coordinator:2083/2104). The core defect (store.load_mapping, legionella.py:264 at DEBUG) stands |
| D14-k1-15 | confirm | low -> low | seams=35 instances=1; removing a clear gives 2; null 0 |
| D14-k1-16 | confirm | low -> low | seams=37 instances=2; removing the worker hop gives 3; null 0; probe report_cpu_ms 3.22 (finder 5.05, provisional) |
| D14-k1-17 | confirm | medium -> medium | seams=21 instances=14, probe diverging_surfaces=4; dropping `adopted` gives 15/0; nulls 0. The 14 counts calls: 12 distinct sites (config_flow.py:1875 is one lambda counted 3 times) |
| D14-k2-1 | confirm | low -> low | universe=86 open_with_detector=3; nulling detectors gives 2, then 0 |
| D14-k2-A1 | confirm | medium -> medium | probe_refused_days 407, ring_rows_2d 0; with --bound 7 and 94; nulls 6 and 95 under both |
| D14-k2-A2 | confirm | low -> low | escaped_plants=4 -> 0 with --literal; null 0. The planted plan_step_index spot is also caught by features.py D7-s3-03 |
| D14-k2-A3 | confirm | low -> low | escaped_spellings=3 -> 0 with --bare; null 0 raw, 23 quarantined |
| D14-k2-A4 | confirm | low -> low | quiet_declared_stale=3 -> 0; dead-polling null refused 3/3 |
| D14-k2-B1 | confirm | high -> medium | --cop-ratio 0.9: 4 of 4 adopted nights outside the bar; null at 1.0 gives 0; outdoor bias 2.5 K gives 4/4. With book_measured (meter or COP sensor installed) the COP half reads 0, so it reaches only installs with neither. The outdoor half does not depend on a meter |
| D14-k2-B2 | confirm | low -> low | live arm 953 and 1318 of 2000 moved (finder 1592 and 2000; a race count); copy and null arms 0. No shipped concurrent path demonstrated |
| D14-k2-B3 | confirm | low -> low | exact match: pumps_unfenced 1, record_unfenced 1, others 0 |
| D14-k2-B4 | confirm | low -> low | 2 of 8 spellings keyed; np.maximum plant gives {} |
| D14-k2-B5 | confirm | low -> low | base 0, gutted 0, perturb 1, null 1 |
| D14-k2-C1 | confirm | low -> low | err_spring 60, err_autumn -15 min; all 0 under --fix; reachable through pump_arbiter.apply -> duty_switch._approach_pass |
| D14-k2-C2 | confirm | medium -> medium | 2 of 5 cells over the bar (0.9094 %, 0.2393 %); --seeded gives 0; with dhw_enabled=False the certificate's own space-only readings reproduce |
| D14-k2-C3 | confirm | medium -> medium | misjudged=2 (scenario_savings_sek=-60.0 published) -> 0 with --fix; nulls hold |
| D14-k2-C4 | confirm | low -> low | barrier_counted 80 under no plant, --plant and --plant2 (blind); --control gives 81. Baseline latch-word count is 41, not 42 |
| D14-k2-D1 | confirm | low -> low | escaped 1 -> 0; node-child read rc=0 against a Python-child plant rc=1; replacing the vendor file with a stub breaks docs_build |
| D14-k2-D2 | confirm | medium -> medium | dark_except 229 of 269 -> 142; an if-guard plant is caught (rc=1) and the same guard as try/except is not (rc=0) |
| D14-k2-D3 | confirm | low -> low | escaped 5 -> 2; null 0. About 2–3 of the 5 are live governance grammars |
| D14-k2-D4 | confirm | low -> low | readme_language_fails=0 with a 7th catalog; the services null fails as expected |
| D14-k2-D5 | confirm | low -> low | planted edge: relative 3, absolute spellings 0; resolving absolute imports gives 3/3 |
| D14-k2-D6 | confirm | low -> low | module-level fault 1, function-scope 0; no live instance in the two cited programs |
| D14-k2-E1 | confirm | medium -> medium | blind_refusals 2 of 2 -> 0 with --perturb; null_final_refusals=1 under both; reaches nightly.yml through guard --require-green and --automerge-check --hold |
| D14-k2-E2 | confirm | low -> low | instances_refused 2 of 3; planted-HOME 0; repaired 0 of 2 |
| D14-k2-E3 | confirm | low -> low | pad_false 2 of 2 -> 0 --fixed; bus.sh self-test pad-only fail 1. The embedded source joined two scripts; split at the separator before running |
| D14-k2-E4 | refute | low -> low | divergent=3 -> 0 and null 0 of 5 reproduce, but the reference `family()` is the ref-listing rule. topic_grammar.owner_topic, the grammar's own rule for which group a head answers for, gives R10-STORE for all three heads (0 divergent), and group_of agrees |
| D14-k2-E5 | confirm | low -> low | live_head_cancels 2 of 2 -> 0; nulls hold. Gap already named in dev/audit/rca/r10-livehead-cancel.md (countermeasure 4, Not built); new point: cancel lacks the ci-probe/ namespace guard |
| D14-k3-1 | confirm | medium -> low | replay 0 on both fixtures. Perturbation (a) gives state_class_legal 3 and (b) gives total_increasing 4, with replay counts staying 0. tests/entities.py and nightly_ha a3 catch (a); only TOTAL_INCREASING monotonicity is caught by nothing found |
| D14-k3-2 | confirm | low -> low | unit_unjudged 5/7; with the table row, the planted wrong unit gives 0 -> 23; the row alone gives 0. tests/entities.py:7216 already catches the planted unit |

Each line in verdicts.jsonl carries its full readings, the commands, load1 and thread_factor, and the attacks run.
