# D6-s7, audit round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Scope: the 36 files the round-12 delta gives this seat.

## Method

- M1: `text_ledger.py units --dim D6` lists 3840 units in the 36 files; each has a row in `LEDGER.tsv`.
- M2: each claim was decided by reading or running the code or git history at the baseline: 1875 true, 59 false, 208 stale, 797 unverifiable, 901 units carry no claim.
- M3: `plant_each.py` runs the ledger check with a planted sentence per file.
- `false_claims.py` with `probes.py` re-decides 62 of the false or stale claims by execution. They were run on the export and on an unmodified baseline tree with the same counts; `--fix-all` gives 0; three true controls count 0.
- `plan_facts.py` decides the SHAs, tags, paths, symbols and merge pairs of the plan record against git.

## Limits

- A ledger `command` cell may abbreviate a batched check; the probes are the replayable evidence. False or stale rows without a probe rest on one reading.
- The export overlays `tools/audit` from a later main. Probed claims were repeated on the unmodified baseline; the other rows citing `tools/audit` were not.
- The plan is mostly a dated record. 213 of its rows are marked false or stale, many of them present-tense words inside dated entries; the finding rests on its probes, mostly from sections that instruct a reader today.
- Of 22 rows marked true drawn at random and looked over (sentence, command, result), none read as wrong; two cite weak evidence.

## Findings

| id | file | probed | ledger false or stale | claim |
|---|---|---|---|---|
| D6-s7-01 | `dev/governance/dimensions/D0.md` | 1 | 1 | The trap says the DHW seed set is unguarded; `tests/optimality.py` races and pins it on `_SEED_CELLS`. |
| D6-s7-02 | `dev/governance/dimensions/D1.md` | 1 | 2 | Step 6 names pump-signal states among the lines `d1-parsers` prints; no printed line is in `pump_signals.py`. |
| D6-s7-03 | `dev/governance/dimensions/D11.md` | 1 | 1 | The trap says the merge enumerator reads a subject suffix; it reads the API and keeps the suffix as its offline fallback. |
| D6-s7-04 | `dev/governance/dimensions/D12.md` | 2 | 2 | Step 1's universe command exits non-zero in the export; the published heat loss is called below the effective UA whenever the ratio left 1. |
| D6-s7-05 | `dev/governance/dimensions/D13.md` | 5 | 5 | Five sentences describe instruments as they were: `fetchWindow` reads reviews too, the exclusion list exists, the base harness reports per check-run name, and record pull requests merge without a review seat. |
| D6-s7-06 | `dev/governance/dimensions/D14.md` | 1 | 1 | Three class statuses are named; the ledger holds a fourth, `prototype-only`. |
| D6-s7-07 | `dev/governance/dimensions/D15.md` | 1 | 1 | Step 6 re-runs `Cusum` against the `accuracy_drift` latch, which only `SnapshotRing.observe_bias` drives. |
| D6-s7-08 | `dev/governance/dimensions/D17.md` | 1 | 1 | The owed cell is placed on the away step as an `option` line; the weekend and holiday fields are sections of the comfort step and no such line is printed. |
| D6-s7-09 | `dev/governance/dimensions/D2.md` | 1 | 1 | Step 5 grades "the confidence gate"; `adoption_decision` reads no confidence, it gates on the UA interval half-width. |
| D6-s7-10 | `dev/governance/dimensions/D3.md` | 2 | 3 | Step 1's universe command samples 8 mutants and prints an unpinned count, not the sites; step 5 reads a CPU column the gate table does not print. |
| D6-s7-11 | `dev/governance/dimensions/D4.md` | 1 | 1 | Step 1's universe command exits non-zero in the finder's export, which has no repository. |
| D6-s7-12 | `dev/governance/dimensions/D5.md` | 2 | 2 | Steps 1 to 3's universe command exits non-zero in the export; `heat_loss_kw_per_c` is called below the effective UA once the loss ratio leaves 1, but reads above it at any ratio under 1. |
| D6-s7-13 | `dev/governance/dimensions/D6.md` | 1 | 1 | Step 2's population command exits non-zero in the finder's export, which has no repository. |
| D6-s7-14 | `dev/governance/dimensions/D7.md` | 3 | 3 | Steps 2 and 4 send the seat to `ThermalModel` presets, `last_buffer_trajectory` and write-once wording that do not exist. |
| D6-s7-15 | `dev/governance/dimensions/D8.md` | 1 | 1 | The trap spells the class `HeatpumpOptimizerSensorBase`; the class is `HeatPumpOptimizerSensorBase`. |
| D6-s7-16 | `dev/governance/dimensions/D9.md` | 2 | 4 | The trap counts two `sleep(0.002)` yields where `optimizer.py` has three, one at the head of `_lbfgsb_restart`; round 2's harnesses are cited at the wrong commit. |
| D6-s7-17 | `dev/governance/dimensions/criteria/D10-criteria.md` | 1 | 1 | The page says `manifest.json` declares platinum; it declares gold. |
| D6-s7-18 | `dev/governance/roles/COMMON.md` | 5 | 5 | The contract calls every finder tree an export without `.git` and lets only D11 read GitHub; eight dimensions get worktrees and the driver lets D13 read GitHub. |
| D6-s7-19 | `dev/governance/roles/designer.md` | 1 | 1 | Step 2 cites step 17 of a nine-step contract; the rules are `fixer.md` step 17. |
| D6-s7-20 | `dev/governance/roles/fix-review.md` | 1 | 1 | The outside-reviewer item exempts an automatic merge of main made by this project; decision 0017 has no identity of the project push to a fork. |
| D6-s7-21 | `dev/governance/roles/fixer.md` | 4 | 4 | A decision path is dead, `prepr.sh` prints no D12 matrix line, round harnesses are in the tree, and `coordinator_attrs` counts writers outside the class. |
| D6-s7-22 | `dev/governance/roles/orchestrator.md` | 9 | 9 | Nine sentences disagree with the contracts, rulings or code they summarise (a quotation gone from its source, a dead path, reviewer timing, who moves a head, which red owes an answer, the lease rule, merge route, standing seats, triage verdicts). |
| D6-s7-23 | `dev/governance/roles/standing.md` | 1 | 1 | The autofix hold is to be read with `failure_logs.sh`, which selects completed failures only and cannot show a queued or running job. |
| D6-s7-24 | `dev/programme/plan-2026-09-open-issues.md` | 12 | 213 | Present-tense sections send a reader to eight moved or deleted paths and state superseded rules; row #771 is a word-for-word copy of row #770. |
| D6-s7-25 | `docs/CONTRIBUTING.md` | 2 | 2 | The page names one body heading that refuses `n/a`, but the licence heading refuses it too; and it says every push to main runs CodeQL, but a light push skips it. |

All are severity low, class hygiene.

## Non-findings

- Every unit of the 36 files has a ledger row, and a planted sentence is refused in each file: files_closed=36 files_open=0.
- Release tags the plan pairs with a commit resolve to that commit: tag_live=4, no mismatch.
- Pull-request and SHA pairs of the plan hold; the 8 the harness prints as mismatch are squash commits of the right change whose subject lacks the number: pair_live=90 pair_mismatch=8.
- D16.md, DX0.md, the D4 and D5 criteria, architect-planner.md, design-review.md, judge.md, proposal-triage.md, root-cause.md, standing-dispatch.md and standing-tick.md hold no false or stale row: 0 rows in those files.
- fixer.md's list of mechanical block classes equals bus.sh's at the baseline: 13 classes in both.
- A published loss equals the effective loss at ratio 1 (control for the D5 and D12 claims): control_false=0.

## Not finished

- D6.M2: 797 claims have no deciding check here: 770 in the plan record (issue and review state, runs, past measurements, 43 commit SHAs absent from the repository) and 27 in the contracts and briefs.
- D6.M2: GitHub links of the plan record were not requested: COMMON.md bars D6 from reading GitHub.
- D6.M1: The live Pages site and handed-over items on files outside the 36 are outside the round-12 scope and were not measured.

## Harnesses

- `dev/audit/rounds/round12/D6/s7/false_claims.py`
- `dev/audit/rounds/round12/D6/s7/probes.py`
- `dev/audit/rounds/round12/D6/s7/plan_facts.py`
- `dev/audit/rounds/round12/D6/s7/plant_each.py`

## Leads

- `custom_components/heatpump_optimizer/sysid.py` (comment near the (U+L) basis note): Same wording as D5.md and D12.md: the published loss is said to read below the effective UA, which fails for a loss ratio under 1.
- `tools/audit/enumerate.py` (d17-features): Reads only a step's `data`; fields inside `sections` (weekend, holiday and others) are not printed, so D17's universe omits them.
- `dev/audit/config/identities.json` (sysid-bias): Names `sysid.identify` and a confidence gate; production fits with `identify_slab` and gates on interval width.
- `tools/audit/text_ledger.py` (usage line, check): `check --dim D6 LEDGER --plant FILE...` as documented exits 2, unrecognized arguments; it parses only with the options last.
- `.github/workflows/governance.yml` (record job summary): The summary says a refusal fails the job while the refusal step is continue-on-error.
- `tools/pr/prepr.sh` (comment above mutants_line): Says five operators and file order; mutant_run.py has seven and draws changed lines first.

## Exposure

dev/programme/plan-2026-09-open-issues.md (a cell of this seat) recounts earlier findings and dispositions; dev/governance contracts cite finding ids; dev/programme/RULINGS.md, HANDOVER.md, decisions 0010, 0011 and 0017, and git history up to the baseline were read as evidence. One recursive search printed lines of dev/audit/rounds/round4/D12/units.py and others matched register, plan and triage files. No GitHub read.
