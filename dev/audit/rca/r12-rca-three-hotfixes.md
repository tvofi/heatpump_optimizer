# r12-rca-three-hotfixes: two merges landed before any suite had judged their heads

Covers the red-main hotfixes #4993, #4999 and #5003 between v11.3.3 and v11.3.4. Times are UTC, 2026-12-29.

**Cause.** #4992 and #4997 each merged with a defect that was already in their own branch. The merge accepted a cloud receipt in place of GitHub's `gate`, and that receipt did not name the script that fails on the defect.
**Process state.** (c), for all three.
**Countermeasure.** None built. The round 13 cutover to the standard ruleset already removes the path. No roster group carries that removal as an item.

## 1. Which merge brought each red

| hotfix | brought by | commit in the branch | what failed on `main` | first red run |
|---|---|---|---|---|
| #4993 | #4992, `a3e096eafd`, 02:00:30 | `f3a8cd8d8d` adds `_ThreadHandle._library` | `governance / policy-docs`: `unread_private_globals` 0 to 1 | 52429627783 |
| #4999 | #4997, `e28cacf1a6`, 05:07:07 | `7338107c49` adds `learned_note(entry: Any)` | `tests / fast (3.14, 4/4)`: `doc_claims.py`, check #4476 | 52453910636 |
| #5003 | #4997, the same merge | `4a8cea9250` replaces `ThermalLearning.sync_settings` with `async_apply_param_edit` | `tests / fast (3.14, 3/4)`: `features.py`, 4 of 6439; `2/4`: `entities.py`, 5 of 3492 | 52453910636 |

Attribution is by `git log -S` on each symbol. The merged tree equals the pull request's head tree for #4992 and #4997, so a run at the head was a run of the merged `main`.

### #5003 was not caused by #4997 meeting #4966

Its title and body describe a clash between batch K (#4997) and M8 (#4966). The runs do not support that. `635bdf6d34` is the last batch K commit before the branch took in the `main` that held M8.

| tree | `features.py` | `doc_claims.py` |
|---|---|---|
| branch alone, `635bdf6d34` | 4 fail | 1 fails |
| `main` alone, `c7a197c4b1` | 0 fail | 0 fail |
| joined, `00bcade9a1` | the same 4 fail | the same 1 fails |

The branch already held a `ThermalLearning` class with `sync_settings` at `da5583b5ae`. Its next commit, `4a8cea9250`, removed the method. The four failing checks are the snapshot published before any await (D7-s1-82), the re-anchor on a new heat loss (#4927), the single save when both learners reset, and the stale `sync_settings` disposition (#1523).

`features.py` was not run at `da5583b5ae`, so naming `4a8cea9250` rests on its diff and on what the checks say, not on a before-and-after run.

## 2. Which checks existed, and whether they ran at the head

| hotfix | cheapest check that names it | cost | run at the head before the merge? |
|---|---|---|---|
| #4993 | `arch-score` (`tools/audit/archscore/gate.py`) | 94 s in CI, 84 s here | Started, not finished. It failed at 02:03:08, naming `unread_private_globals 0->1`, 2 min 38 s after the merge |
| #4999 | `tests/doc_claims.py` | 233 s in CI | No record of a run. The CI shard was cancelled at 05:12:36 |
| #5003 | `tests/features.py` | 1384 to 1819 s in CI | No record of a run. The CI shard was cancelled at 05:12:34 |

Reproduced here:

- `gate.py` exits 1 on `1206c588d5..e82b54a87b` and names the counter. It exits 0 on the hotfix, `a3e096eafd..84ae521aad`.
- `doc_claims.py` exits 1 at `00bcade9a1` and `e28cacf1a6`. It exits 0 at `c7a197c4b1` and at the hotfix merge `15f1fb6415`.

`4a8cea9250` was committed at 00:49 and merged at 05:07. That interval holds eight runs of `features.py`.

**Tested together with `main` as it then was?** The heads contained it: `e82b54a87b` had merged `1206c588d5`, and `00bcade9a1` had merged `c7a197c4b1`, each the `main` tip at the merge. The checks had not run on that joined tree:

- #4992: the receipt names head `e82b54a87b`, but its `ci.json` holds runs on `f3a8cd8d8d` against `0028090ae3`, carried forward. `arch-score` and `policy-docs` are not in it.
- #4997: the receipt names the right head and the right `main`. It holds no log, and its one exit code is `PRE-PR rc=0`; it names none of `features.py`, `entities.py` or `doc_claims.py`.

## 3. Process state: (c)

The process existed. `orchestrator.md` section 11 asks for "`gate` passed at the head. Absent is not green." An owner ruling lets a cloud test stand in "when GitHub's own run is missing or was cancelled" (`dev/programme/RULINGS.md`).

It was followed as its tool reads it. `merge_train.py classify --stage merge --ciproxy-lane` returns `ready` on a signed `CI-RECEIPT.md` with `Gate-Status: PASS` and a non-empty `Gate-Checks`. Two properties let these heads through:

- No script or lane has to be named. #4997's receipt lists `gate`, `governance / instrument-self-tests` and `tests / mutation`.
- Every GitHub check still running is cleared, whatever its name (`head_ready.py`, `decide`, the `pending` row). The ruling names a run that is missing or cancelled; the tool also clears one in progress, which is what both heads had. A check that has already concluded red still blocks. Both pull requests were merged between two and three minutes after they were opened.

It is not (a), since the checks existed and ran on `main`. It is not (b), since the tool's conditions could be met without the runs. It is not (d), since nothing the process relied on changed.

**Limit of the evidence.** The ruleset's history is not readable from this seat (403). That the admin merge path was used is inferred: `gate` had not passed at either head, and it is the ruleset's one required check.

## 4. One family

Yes. The code causes are three unrelated edits. The process cause is one: a merge before a judged run, on a receipt that did not say what it covered.

**Reach.** Between the two tags, 21 pull requests merged and 5 were red-`main` hotfixes. #4994 names #4966 as the merge that brought its red. #4966 also merged before its `fast` shards finished. #4995 names no merge, and this analysis did not trace it. By branch name, December up to #5003 has 8 red-`main` hotfixes in 527 merges, that one counted; hotfixes named otherwise are not in that count.

**A second effect.** Of the 12 `main` push runs from 00:39 to 05:07, 11 ended `cancelled` when the next merge superseded them. A red merge was therefore often not named before the next one landed.

## 5. Cost test

Wall-clock over the v11.3.3 to v11.3.4 cycle.

- **Cost of the defect.** `main` was red from #4992 to #4993 for 39 min and from #4997 to #5003 for 240 min. #4999's 48 min lie inside the second span. Together 278 min.
- **Frequency.** 2 of the 16 merges that were not hotfixes brought these reds. Spread over the 16, that is 17.4 min per merge.

| option | standing cost per merge | saves per merge | verdict |
|---|---|---|---|
| Require `arch-score` and `doc_claims.py` in the receipt | 3.9 min, run side by side | 2.4 min (#4993 only; #5003 still holds `main` red) | fails |
| Require `features.py` as well | about 30 min | 17.4 min | fails if the merge waits for it |
| Retire the receipt path at the round 13 cutover | no new code or check | all three | already decided |

The third option is the first rung, delete. `standing-merge.md` says the admin merge "retires at Round 13 cutover (post-`v12.0.0`)" and that all merges then land through ruleset `23698884`. That ruleset requires `gate`. `tools/ci/gate.py` fails when an owed `arch-score`, `policy-docs` or `fast` job is red, pending or cancelled with no other run. Each of the three heads would have been refused.

The price of that route is the wait: the `main` run on `15f1fb6415` took 105 min to reach its `gate`. The cutover decision already accepts it.

## 6. Countermeasure: none

Build nothing. Two facts for whoever plans round 13:

1. **The removal has no owner item.** `standing-merge.md` and the merge-methods study state it. No group in the roster at `6c71d03778` lists it. If it slips, this family stays open, because the receipt rules on `main` are unchanged since these merges.
2. **What the cutover does not cover.** The ruleset does not require a head to be up to date with `main` (`strict_required_status_checks_policy: false`). Two heads that are green apart and red together can still land. None of these three was that case.

## 7. Not established

- `cycle_lane.py` (`winter/1z/dhw`) is red on `main` from `e28cacf1a6` and still red after #5003. It was not red at `84ae521aad`, and the run on `c7a197c4b1` was cancelled, so the merge that brought it is not known.
- After #5003, run 52487751878 still failed on `entities.py` (1 of 3492, a stale `CONF_BUFFER_COOLING_RATE` disposition) and on the recorded closures (`dev/audit/config/bundles.json`).
