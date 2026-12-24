# Architecture score study, step 2: the adversarial verifier

Code read: main at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN). Evidence `a8b005fd`, S1 `49c2eff4`, S2 `ddfc696f`, S3 `3eb2b6ad`.
**On record before the held-out rows were opened (24 December, 13:20Z):** the tables scored are S1 `49c2eff4725621d216e253abca1fe595b3b47dea`, S2 `ddfc696f18e7cc8b0ae12ce330f325c01f87f5f4`,
S3 `cbd2c6537505c5302a924ea640eb4b98b41f27ef` (`TABLE-FINAL.json`, every arm as in its first reading). The harness is `scripts/heldout.py` and `scripts/heldout_merges.py` as in this commit.
**State: STAGE 1. The held-out rows have not arrived; every verdict below rests on open rows and on the code.**

## Verdicts

| proposal | verdict | the one reason |
|---|---|---|
| S1, cost | **holds in part** | every number reproduces and the footprint survives new controls; the size of its weight (8.93) is a chosen scale, not a measurement |
| S2, convergence | **refuted as a table**; its reading of the arms holds | the linear price rewards what its own data says carries no signal, and its gain over today vanishes when moves are resampled |
| S3, games | **refuted on one point** (footprint out of the gate); the rest holds in part | with that gate off, one removed clone copy pays for 1,963 added footprint statements |

## What was run again

| study | scope | result |
|---|---|---|
| S1 | `run_all.sh EV churn`, change counts rebuilt from history | all data files and the table identical |
| S2 | all eight scripts | all eight printed results identical |
| S3 | `analyse.py`, `s3_table.py` | identical (`analyse.py` with `games.json` alone) |
| S3 | games and move vectors, measured from the code | still running at this stage |

`python3 scripts/compare_runs.py RERUN PUBLISHED FILE..`

## S1, cost: holds in part

- **Holds: the footprint says where defects arise.** b 0.169 (0.100, 0.236) as published. Controls S1 did not run: size and change in tenths 0.175 (0.101, 0.257); outside
  `coordinator.py` 0.222 (0.062, 0.334); inside it 0.153 (0.032, 0.313); only fixes of problems reported from use, which no auditor went looking for, 0.271 (0.125, 0.412).
  No single pull request moves it by more than 0.014. The last control answers S1's own objection "auditors look where they are sent". `scripts/break_footprint.py`
- **Weak: it leans on round 10.** Without that round 0.100 (-0.001, 0.194).
- **Holds: presence, not amount.** Among coupled functions the amount reads 0.030 (-0.281, 0.259).
- **Holds: the clone weight is out of proportion.** I expected S1's narrow interval to come from its prior. It does not: with the prior 2.5 and 5 times wider the
  weight reads 0.10 (-0.24, 0.61) and 0.14 (-0.25, 0.70), against 8.93 today. `scripts/tau.py`
- **Not shown: 8.93 for the footprint.** It is 3.39 units per per cent, chosen to keep today's largest number. Only ratios between arms are measured.
- **Its form contradicts its finding.** S1 says trimming statements has no support, then prices statements: `footprint_static_clean`, a pure respelling, pays 2.58 against 0.29 today.
- **Side effect:** five of M3's seven parts read NULL instead of IMPROVES, because removing clones pays nothing.
- **Causation is not shown**, as S1 says itself (after a fall: -0.18, -0.52 to 0.14).

## S2, convergence: refuted as a table

- **The gain does not survive.** S2 resamples fixes only. In S2's own code, with moves resampled: +0.046 (-0.005, +0.098); moves and fixes: (-0.018, +0.117).
  `scripts/s2_move_bootstrap.py`. A replay written without S2's code gives +0.016 (-0.080, +0.117). `scripts/replay_own.py`
- **It is round 10.** Replayed without that round the gain is +0.003. In round 12 the proposal does worse than today (4 pairs fewer of 67).
- **A rule that reads no arm does as well.** "Smallest change first" gives +0.074 against the proposal's +0.046.
- **The linear form is against its own evidence.** S2's shape test ranks present-or-not (-129) over log2 (-106) over linear (-69), and it proposes the linear one.
- **It is the easiest table to game.** The respelling above pays **45.6**, twice the standing target of 22.7. All games together pay 65.0 (today 19.3, S1 10.2, S3 7.6).
- **Holds:** multi-assigned attributes add nothing beside the footprint (S1's joint fit agrees: -0.01 under all three priors).
- **Holds as "not shown":** clones carry no signal S2 could find. S2 rightly does not call that zero.
- Its README says every test has a shuffled null; `confound.py` and `classes.py` have none.

## S3, games and robustness: one point refuted, the rest in part

- **Refuted: taking `coord_footprint` out of the gate.** It is the one arm with evidence behind it, and it would become the one arm a fall elsewhere can buy off.
  Statements that may be added at the PIN while the change still reads IMPROVES, for one instance less of another arm: clone copy **1,963**, layer violation 228,
  private reach 167, literal copy 24, card copy 23. Under today's, S1's and S2's tables: 0. `scripts/tables_on_games.py`, section 3.
  In fairness: of 312 merges only two change verdict this way (#2712, #3835; 1 and 3 statements). The risk is what it invites, not what happened.
- **Holds: the form with +10.** It takes the cliff off the last few copies (one clone copy 1.99 to 0.83) and cuts what games pay from 19.3 to 7.6, at tau 0.976 on the moves.
  It does not remove a game: all nine clean ones still read IMPROVES.
- **Holds: `public_unused` into `dead_members`.** In every panel each function charged by the first is charged by the second (5 of 5, 1 of 1, 1 of 1). `scripts/overlap.py`
- **Condition not met:** the table says three arms need counter fixes first. `three_counters.patch` applies, but nothing in the study measures it. It moves
  the PIN itself: footprint 2509 to 2517, **clone copies 6 to 17**. Every statement about "the last six copies", in all three studies, is about a blind counter.
- No write-up came with the table: its README covers stage 1 only.

## Held-out rows

Pending. `scripts/heldout.py` holds the pass and fail rules, written before any held-out row was read, and was tried on a planted split of the open rows.

`Carry: R12-OWNER-ARCHSCORE-STUDY` applies to every finding above.
