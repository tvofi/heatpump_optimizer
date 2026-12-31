Fix review: merge 52fc2a7f859a692e43a772f2a32c690f269c1718

# review-r13-ha-deps-pr3-delta (third round, delta only)

**Nothing in the change blocks. The merge is exact, and nothing was lost or doubled. But CI is red at this head: `tests / replay` and `tests / fast (3.14, 1/4)` need a green re-run before the merge (N3, N4).** I found no sign that this change causes either red.

Reviewed: `bafd9cb66c..52fc2a7f85`. The verdict on the rest of the change carries from `probe/pre-t-review-r13-ha-deps-pr3b`.

## 1. The merge

`git merge-tree` of `bafd9cb66c` and `112bd310b5` gives tree `e1ad5ff6b3`, which is the head's tree. The result is the same with this repository's merge drivers and in a clone that has none configured. There was no conflict.

## 2. What left the branch's own diff

All of it is on main through #5041 (`f0bc7a277d`). For each file I counted every added and removed line: the old own diff must equal the new own diff plus what #5041 brought. **No line is unexplained in any file.**

| file | after the merge |
|---|---|
| `CODEOWNERS`, `nightly-ha/action.yml`, `CLAUDE.md`, `dependabot_merge.py` | equal to main; left the diff entirely |
| `dependabot.yml`, decision 0011, `tests/entities.py`, `tests/typing_ruler.py` | byte for byte the reviewed version; #5041's part left the diff |
| the other 45 files of the change | byte for byte the reviewed version |

The count compares lines, not their order. Order is covered by the second and third rows, where the files are identical to the reviewed ones.

## 3. What main brought

From `bafd9cb66c` to this head 17 files differ, all from #5037 and #5039: the audit workflows, `scopes.json`, the governance texts, `enumerate.py`, `closeout.py`, `round_metrics.py` and `check-wave-script.mjs`. None is a lock, a pin, `tests/typing_budgets.json`, a file under `.github/` or `custom_components/`. Nothing the reviewed change relies on moved.

Run at this head:

| check | result |
|---|---|
| `tests/entities.py` | all 3527 checks pass |
| `typing_ruler.py --mypy`, new environment from the head's lock | all 10 checks pass |
| `typing_ruler.py` (source checks) | all 15 pass |
| `check-wave-script.mjs` | 383 passed, 0 failed |
| `closeout.py --self-test` | 92 checks, 0 failed |
| `enumerate.py --self-test`, `round_metrics.py --self-test` | pass |
| `selftest_wiring.py --check`, `structure.py`, `ha_floor.py check` | pass |

In this box's ready-made typing environment the ruler reports 29 errors. That environment still holds `homeassistant-stubs`; the clean one does not, and passes, as does the `tests / typing` lane.

## 4. The earlier notes

**N1, still a note.** No row of `tests/entities.py` runs the bump workflow's source step. Neither file moved since the last round.
Carry: r13-ha-deps

**N2, still a note.** The source step still reads `echo "sha=$(git rev-parse --verify HEAD)"`, so a failing `git rev-parse` leaves the step green. A wrong or empty pin stops the run later, as shown in the last round.
Carry: r13-ha-deps

## 5. New notes

**N3, note: `root-cause-unanswered: tests / fast (3.14, 1/4)`.** The only failing script is `tests/harness_headers.py`: `sysid_estimator_frontier.py` used 351.3 CPU-seconds against a limit of 240. The same check failed on main at `3080188d92` (266.9 s), which does not hold this change, and at four other heads (`546a9c4677`, `558d111d6a`, `db46806189`, `e8569b9bf3`: 262.5 to 357.5 s). It passed in 17 other recent runs. The time follows the run, not this change. The body does not answer this red.
Carry: dismissed: also red on main without this change; a green re-run is needed before merge

**N4, note: `root-cause-unanswered: tests / replay`.** Two cost figures are just over their budgets: `loop_cpu_ratio` 0.2286 against 0.2269 (`install-away.json`) and `cpu_ratio` 2.726 against 2.708 (`synthetic-dhw-only.json`). Both are 0.7 % over. I ran the synthetic fixture four times each on main `112bd310b5` and on this head, alternating (`harness/cost.sh`, `harness/cost.txt`; the script is mine):

| mean of 4 | main | head |
|---|---|---|
| `cpu_ratio` | 3.126 | 3.066 |
| `loop_cpu_ratio` | 0.2425 | 0.2368 |

The head is not dearer; single runs of one tree differ by 3 % or more. The absolute values belong to this box and cannot be held against the budgets. `install-away.json` was not measured, since one run takes about 18 minutes. No other recent run of this lane was found to compare with. If the re-run is red again, that fixture needs its own comparison.
Carry: dismissed: no cost increase measured here; a green re-run is needed before merge

**N5, note.** The body's `## Head` says "no file main moved is a file this change touches". That is wrong: main and the branch both changed the eight files of #5041. The merge is clean because both sides hold the same lines there. The carried verdict posted on the pull request repeats the sentence.
Carry: dismissed: a body sentence to correct, no effect on the code

## Main has moved since

Main is now `1a7fac2950` (#5044, #5050: evaluation records and six lines in `tests/closures.json`). The head merges with it without a conflict, with and without the merge drivers.

## Not done

The gate and the mutation table were not run, as ordered; the `tests / mutation` lane is green at this head. The red history was not read. `tests / nightly-status` is red too; it grades main's nightly run, not this change. The `gate` was still running when I last looked.
