# Architecture score study, step 2: the adversarial verifier

Code read: main at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN). Evidence `a8b005fd`. Tables judged: S1 `49c2eff4725621d216e253abca1fe595b3b47dea`,
S2 `ddfc696f18e7cc8b0ae12ce330f325c01f87f5f4`, S3 `cbd2c6537505c5302a924ea640eb4b98b41f27ef` (`TABLE-FINAL.json`).
**Order on record:** these shas and the held-out harness were pushed in `c00385f0` (13:16Z, 24 December); the held-out rows were fetched after that. The harness was not changed since.

## Answer for the judge

1. **No proposed table beats today's on the rows it never saw.** Gain per touch over today's: S1 -0.020 (-0.048, 0.004), S2 -0.008 (-0.024, 0.011), S3 +0.0005 (-0.002, 0.003).
   By the brief's own rule that is a valid result: the weights stay, and the record says so.
2. **The one positive finding weakens.** The footprint's slope is 0.169 (0.101, 0.240) on open rows and **0.073 (-0.038, 0.180)** on held-out rows. It beats shuffled data (p 0.04), but its interval holds 0.
3. **What survives needs no new weight**: S3's counter corrections, and S3's reading that `public_unused` repeats `dead_members`. S3's form with +10 changes little either way.
4. **One proposal should be refused outright: taking `coord_footprint` out of the gate.** One removed clone copy would then pay for 1,963 added footprint statements.

| proposal | verdict |
|---|---|
| S1, cost | **holds in part**: every number reproduces; its table does not hold up on held-out rows |
| S2, convergence | **refuted as a table**, by its own stated test and on open rows; its reading of the arms holds in part |
| S3, games | **holds in part**: games, counters and form hold; the footprint gate is refuted |

## Held-out rows

43 fixing pull requests, 37 usable; no id and no pull request in both sets. `python3 scripts/heldout.py EV HELD S1 OUT.json`, `python3 scripts/heldout_merges.py PIN HELD S1 S2 S3`

| rule, fixed beforehand | result | reading |
|---|---|---|
| R1 footprint above 0 | 0.073 (-0.038, 0.180), ratio 1.08, p 0.04; fixes of at most 25 functions 0.100 (-0.064, 0.247), ratio 1.10 | **in part**: neither shown nor refuted (S1 refutes at 0 or below, S2 at 1.06 or below) |
| by round | round 9 0.015, round 10 0.165 (0.006, 0.299), round 11 -0.016 | **only round 10 repeats** |
| R2 clones do not clear their null | 0.273 (-0.212, 0.649), p 0.18 | **holds**, but the sign is positive: not shown, not zero |
| R3 a table beats today's | none; table above. Today's own gain over size and changes: +0.019 (-0.007, 0.054) | **fails for all three** |
| S1's own `evaluate.py --test` | over size and changes: today 0.026 (-0.008, 0.069), proposed 0.003 (-0.023, 0.034) | agrees |
| 42 merges | verdicts changed: S1 2, S2 1, S3 2. Both of S3's are footprint rises (+2 and +12 statements) that become IMPROVES | the hole is used in practice: 2 of 4 rises |

- S2 wrote that it is refuted if "the proposal does not beat today's table". It does not.
- S3's table was tuned on open merges, not on defects, so R3 says little about it: it neither helps nor harms.
- **Power is low.** 0.169 and 0.073 differ by less than their joint error, so this is a failure to confirm, not proof of absence.
- **Beside the first result, not instead of it:** the replay on held-out merges has 12 pairs, too few to say anything (`out/heldout_replay.txt`).
- The multi-assigned arm reads 0.218 (-0.041, 0.363), p 0.005, above the footprint. That speaks against dropping it to gate-only on the strength of open rows alone.
- `heldout_merges.py` stopped on its first call because S3 renamed its table file. It was run unchanged with the earlier copy of the table, which has the same 24 arms (`scripts/table_change.py`).

## Verdict per arm

"Keep" is today's weight. Held-out rows cannot test the arms marked *untestable*: they read 0, or have no place by function.

| arm | S1 | S2 | S3 | verifier |
|---|---|---|---|---|
| coord_footprint | 8.93: **not confirmed** | 0.1 a statement, linear: **refuted** | weight 1, no gate: weight holds, **ungating refuted** | keep 1.0 and the gate; best candidate for a later raise |
| duplication_copies | gate-only: holds in part | keep, undecided: holds | keep, undecided: holds | weight out of proportion to any signal found, yet no replacement was confirmed |
| coordinator_multiassigned_attrs | keep: holds | gate-only: holds in part | keep: holds | adds nothing beside the footprint on open rows; held-out rows disagree |
| params_over_10 | gate-only: holds in part | keep | keep | its interval excludes today's weight, but it does not clear the null (p 0.18) |
| private_cross_module, literal_clone_copies | keep | keep | keep | holds: undecided |
| layer_violations, card_clone_copies | keep | keep | keep | *untestable* |
| hub_solve_writes, shared_inplace_writes, untyped_payload_keys, family_splits | gate-only | keep as guard | keep as guard | *untestable*; both give the same verdict on every rise, so no reason to change |
| coordinator_private_reach, import_cycle_modules, dead_members, card_dead_definitions | gate-only | keep as guard | keep as guard | *untestable*, same |
| public_unused | gate-only | keep as guard | merge into dead_members | **S3 holds**: every function it charged was charged by `dead_members` too (5 of 5, 1 of 1, 1 of 1) |
| the seven gate-only arms | as today | as today | as today | holds; no signal beyond size was found for those that can be tested |

## S1, cost

- **Holds under controls S1 did not run** (open rows): size and change in tenths 0.175 (0.101, 0.257); outside `coordinator.py` 0.222 (0.062, 0.334); only problems reported from
  use, which no auditor went looking for, 0.271 (0.125, 0.412). No single pull request moves it by more than 0.014. `scripts/break_footprint.py`
- **It leans on round 10**: without it 0.100 (-0.001, 0.194). The held-out rows show the same.
- **Presence, not amount**: among coupled functions the amount reads 0.030 (-0.281, 0.259). Yet the table prices statements, so a pure respelling pays 2.58 against 0.29 today.
- **The clone reading is not made by the prior.** I expected it to be. With the prior 2.5 and 5 times wider the weight reads 0.10 (-0.24, 0.61) and 0.14 (-0.25, 0.70). `scripts/tau.py`
- **8.93 is a chosen scale** (3.39 units per per cent), as S1 says. Only ratios between arms are measured.
- **Side effect**: five of M3's seven parts would read NULL instead of IMPROVES.

## S2, convergence

- **The gain rests on resampling fixes only.** In S2's own code, with moves resampled: +0.046 (-0.005, 0.098); both: (-0.018, 0.117). `scripts/s2_move_bootstrap.py`.
  A replay written without S2's code: +0.016 (-0.080, 0.117). `scripts/replay_own.py`
- **It is round 10**: replayed without that round the gain is +0.003. "Smallest change first", which reads no arm, gives +0.074.
- **The linear form is against its own shape test**: present-or-not -129, log2 -106, linear -69 (lower is better).
- **It is the easiest table to game**: the respelling pays 45.6, twice the standing target of 22.7. All games together: S2 65.0, today 19.3, S1 10.2, S3 7.6.
- Its README says every test has a shuffled null; `confound.py` and `classes.py` have none.

## S3, games and robustness

- **Refuted: the footprint out of the gate.** Statements that may be added at the PIN while the change reads IMPROVES, for one instance less of another arm: clone copy 1,963,
  layer violation 228, private reach 167, literal copy 24, card copy 23. Under the other three tables 0. `scripts/tables_on_games.py`, section 3.
  The complaint behind it is real: 33 of 39 stopped merges were stopped by the footprint alone, and three open pull requests are stopped by 4 to 6 statements.
- **Holds: the counter corrections.** With them the clone and literal games stop paying, the static-method game falls from 0.29 to 0.02, and no planned move changes by more than 0.0002.
  They matter more than any weight here. Still open: rename to public 2.81, layer climb 1.58, parameter bag 0.42, card 0.12.
- **Holds: the form with +10.** One clone copy is worth 0.83 instead of 1.99, and the order of the moves barely changes (tau 0.976). It closes no game by itself.
- **Holds: the games change no tested behaviour.** S3 published no log for this, so the suites were run on the PIN and on the PIN with all paying games applied (`scripts/gamed_tree.py`):
  model 468, surface 870, actuation 214, inputs 186, block duty 285, card 1,997 checks pass on both, none fail. `features_plan.py` hit the 420 s limit on both trees after 312 passes
  and no failure, so S3's 245 for it is not confirmed as a finished run. `out/behaviour.txt`

## Correction to stage 1

Stage 1 (`197a0fe4`) said the counter patch moves the PIN from 6 clone copies to 17, and that all three studies therefore read a blind counter. **That is withdrawn.**
It was true of S3's first patch only. With the final patch the PIN reads 6; only the footprint moves, 2509 to 2517 (`out/patch_final.txt`).

## Run again

| study | scope | result |
|---|---|---|
| S1 | `run_all.sh EV churn`, change counts rebuilt from history | all data files and the table identical |
| S2 | all eight scripts | all eight printed results identical |
| S3 | `analyse.py`, `s3_table.py` on the final data | identical |
| S3 | 31 move vectors, measured from the code | identical |
| S3 | the games, measured from the code | all 45 identical |

Not run again: S2's `measure_moves.sh` for its M2 and M3 vectors, S3's `rises.py` and `reviews.py` (they read GitHub).

Every finding above: `Carry: R12-OWNER-ARCHSCORE-STUDY`
