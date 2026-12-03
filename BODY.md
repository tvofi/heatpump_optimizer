R11-CARRY-MERGE-TRAIN part 2 of 3: carries 5-9, built in the shape of the approved design (design/R11-CARRY-MERGE-TRAIN at f94315c18c, parts A and D). Carry 5 (b): one train on main per repository, whatever its state dir. Carry 5 (d): a base-branch policy refusal that `Train.policy_refusal` reads as `wait` no longer spends a merge attempt. Carry 5 (e): #3492's stuck attempt is pinned by a fixture, and it reads green. Carry 9: `merge_train.py green-at`, the recorder of GREEN instants that carry 0's benchmark reads. Carries 5 (a), 5 (c), 6, 7 and 8 are dismissed, each with its reading at this base.

One departure from design part A, raised here. The design names `train.sh` as the refuser of a second train. In this PR the repository lock is held by the train process itself: `merge_train.py` `run`, and `batch` on main, call `repo_train` before any side effect. That process is what train.sh launches: it `exec`s it, and train.sh's exit is the child's. So a second launch through train.sh is refused with `REFUSE one train per repository: ...` in its train.log and rc 2. Three reasons for the move. train.sh has no Python before its venv `PATH` line. macOS lacks flock(1), which `QUEUE_LOCK`'s comment already records. The kernel drops an flock held by the process when that process dies, so a killed train leaves no stale holder and there is no pid-reuse question. A `merge_train.py batch` started by hand, without train.sh, is covered too. A `batch/` rehearsal merges nothing into main and takes no lock.

## Head

539bdebcf302fd2539a30ee56745a7e984920018, merge base a5ce51741d5acbdb578cc77242b1d65a3e17c617 (origin/main at a5ce51741d when the figures were taken; prepr.sh's clean run merged HEAD with origin/main at 60bf20fb40, 2026-12-03T22:41:03Z (date -u)). `git merge-tree --write-tree origin/main HEAD` reports no conflict.

## Mutation proof

Each mutant is a string replacement in a `git archive HEAD` copy, followed by `python3 tools/audit/seat/merge_train.py --self-test` in that copy. The driver is `$SCRATCH/mutants.py`, which prints KILLED when any check reads FAIL.
- 5 (d) accounting: `waits, k = waits + 1, k - 1` becomes `waits, k = waits + 1, k` (a wait spends an attempt, which is the base's behaviour). KILLED, 3 of 885 failed: `carry 5 (d): three policy refusals read wait ... the fourth merge lands`, `carry 5 (d) bound: ...` and `policy refusal null: an unreadable merge state is a wait ...`.
- 5 (d) bound: `if waits >= self.polls:` becomes `if False:`. KILLED by hang: `merge_train.py --self-test` did not finish within 900 s, against about 3 minutes unmutated, at the head before and after the last commit. With the bound gone, a wait refusal never ends, and the self-test's fakes, whose sleeps return at once, loop without end (in this diff's `_pending_wait_self_test`, and in the older `go()` world's unreadable-state check). The last commit gives the first of these a 50-sleep budget that raises Stop. The `go()` world's fake was left unchanged, so the mutant still hangs the run. In CI a hang is a timeout red, so the mutant does not pass silently.
- 5 (b) lock key: `f = repo_train_file(repo)` in `repo_train` becomes `repo_train_file(str(state))` (the key the per-state-dir pidfile already had). KILLED, 3 of 885 failed: `carry 5 (b): a second train for the repository under another state dir is refused ...`, `... sweep and add --auto given no --state-dir read the live train's dir` and `... run and batch on main beside the live train refuse (rc 2) before any train runs`.
- 5 (b) resolution: `live = live_train_dir(a.repo) if a.cmd ...` becomes `live = None if a.cmd ...`. KILLED, 1 of 885: `carry 5 (b): sweep and add --auto given no --state-dir read the live train's dir`.
- 9 earliest instant: `for at in stamps:` becomes `for at in reversed(stamps):`. KILLED, 2 of 885: `carry 9: the instant classify first reads GREEN is the re-run gate's completion ...` and `carry 9 green-at: ...`.
- 9 replay of an unfinished run: `c if c.get("completed_at") and c["completed_at"] <= at else` becomes `c if c.get("completed_at") else` (a run reads concluded before it completed). KILLED, 2 of 885, the same two checks.
- 5 (e) adds a fixture and no production line, so it has nothing to mutate. Its null (reversed attempts read red) is the check that the fixture can fail.

## Null control

- 5 (d): a refusal that is not `wait` (a red required context) still parks after one attempt (`carry 5 (d) null`). The existing `policy refusal with a required context still running waits: the next attempt merges` still holds (2 merges). An unreadable merge state is a `wait` by `policy_refusal`'s contract, so it now waits without spending attempts, up to `polls`. The check that pinned the old count of three attempts now reads 1 attempt and 2 waits, which is still three merges, and it names the reading in the Stop.
- 5 (b): a train for another repository is not refused. An explicit `--state-dir` stands. A hand `add` without `--auto` keeps the default. Once the live train's lock is released, a train after it starts, and an auto add reads the default dir again.
- 5 (e): the attempts' order reversed, with the failure newest, reads red. The fixture is therefore not vacuous.
- 9: a re-run gate still in progress, a required context with no run, and a required red concluded after the gate all read None. An unmerged pull request is left out of the file. Live, `merge_train.py green-at <file> 4029 4059 4053` printed `GREEN #4029 058a6a03c87a 2026-12-03T16:59:25Z`, `GREEN #4059 5ecce031f583 2026-12-03T19:53:19Z` and `GREEN #4053 5b1b94d84cdb 2026-12-03T16:03:25Z`, rc 0. For #4029, `gh api repos/tvofi/heatpump_optimizer/pulls/4029 --jq '"\(.merged_at) \(.head.sha)"'` prints `2026-12-03T19:11:22Z 058a6a03c87aae69b6cb028457bded9532e5fca4`: the GREEN instant is before the merge, at the merged head. `merge_throughput.py`'s `parse_iso` reads all three entries back as `{pr: datetime}`, which is the `--bench-green` reader's own form.

## Figures

- Self-test: `python3 tools/audit/seat/merge_train.py --self-test` prints `885 checks, 0 failed` at the head. `bash tools/audit/seat/train.sh --self-test` prints `ok`.
- Gate scope: `python3 tests/closure.py select --diff a5ce51741d` reads `MODE: SCOPED -- 2 script(s) run, 36 scoped out`. `tests/doc_claims.py` prints `ALL 449 checks PASSED` and `tests/entities.py` prints `ALL 2856 ENTITY CHECKS PASSED`, both with `PYTHONPATH=tests/hastub`. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff a5ce51741d` prints `Architecture score: dS +0.0000 NULL`. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` reads `ok target nonproduction_merges 453 <= 454 + band 5`.
- Carry 5 (b) sibling seams. Train starters: `git grep -nE 'train\.sh"? (--queue|add)|merge_train\.py"?\)? (batch|run|add|sweep)|auto_train_argv\(' -- tools .github ':!*.md'`. Production callers, each with its disposition:
  - `train.sh:541`'s `batch` and `merge_train.py` `run`: take the repository lock in this diff.
  - `train.sh:483`'s `add`, and `auto_train_argv` at `add` and `sweep`: start a train only through train.sh, so the lock covers them. With no `--state-dir` they resolve to the live train's dir (`resolve_state_dir`).
  - `tick_loop.sh:209`'s `merge_train.py sweep` passes no `--state-dir`. This is PC-1113-16's path to the default state dir, and it now joins the live train.
  - `bus.sh:654` always passes `--state-dir "$HPO_BUS_TRAIN_STATE"` and returns earlier while that is unset, so it never reaches a default.
  - The remaining hits are self-tests, a usage header and a comment.
- Carry 5 (d) sibling seams. Merge calls: `git grep -n 'gh", "pr", "merge"\|gh pr merge' -- tools/audit/seat/ ':!*.md'`. Production sites, each with its disposition:
  - `merge_train.py` `land` (the one retry loop): fixed here.
  - `Train.sweep_bots`: one merge of the record PR, no retry loop.
  - `merge_pr.sh:547`: one attempt, `|| exit 1`, no loop.
  - `gh_calls.py:600` and `gh_read.py:801` are self-test rows.
- Carry 5 (e): `latest_runs` keys GATE by `gate_suites`, the newest `started_at` per `check_suite.id`. The fixture's two orders both read green, and its null reads red.
- Carry 9 path neutrality: `green_instant` reads only GitHub's check-run history at the merged head (`commits/<head>/check-runs?filter=all`, through `gh_read.read_pages`, which appends `&per_page=..&page=N` after an existing `?`) and the ruleset's required contexts (`Train.required(pr_head=True)`). Nothing in it reads the landing path. The head and merge state come from REST `pulls/<n>`, because `gh pr view` is GraphQL, which a cloud seat's proxy refuses (403). The live run above first failed for that reason, and the REST read fixed it.

## Red checks

none

## Forward-carry

- Carry 5 (a), PC-1113-11 (the draft): `undraft` is at merge_train.py:1700 at base a5ce51741d and is called in `land` before the merge (:3528). Fixed in 6c4c5addcf, an ancestor of this head. Carry: dismissed: fixed at base 6c4c5addcf
- Carry 5 (c), a queued re-run read GREEN and a red gate read final beside an in-flight run: `run_state` reads any status other than `completed` as pending (:425 at base), and `classify` refuses a FINAL read outside `FINAL_READERS`. Fixed in a9ff592964, an ancestor. Carry: dismissed: fixed at base a9ff592964
- Carry 5 (e), #3492's stuck attempt: the fixture reads green in both listing orders, so no recurrence is enumerable in the tree. The fixture stays as the pin. Carry: dismissed: the fixture reads green at this head
- Carry 6, the baseline harness on the design ref: tag `archive/design-wip/r11-pre-parallel-pipeline` (24a515dfa505) carries the round-10 pipeline-design harness scripts and their data, listed by `git show --stat 24a515dfa505`. Carry: dismissed: the tag carries it
- Carry 7, `REQUIRED` and `MACHINERY_JOBS` in `tools/ci/gate.py`: this part changes no line of gate.py (`git diff --numstat a5ce51741d HEAD -- tools/ci/gate.py` prints nothing). Carry: dismissed: part 2 edits no required name
- Carry 8, the pre-approval precondition: `pre_approval_refusal` is at merge_train.py:3064 at base, built in d198277611, an ancestor. Carry: dismissed: built at base d198277611
- Carry 0's benchmark run, which now has its recorder: on the host holding the train log, `merge_train.py green-at <file> <the window's merged PRs>` and then `merge_throughput.py flow --bench-green <file> --bench-since .. --train-log ..`. Per the design it runs once over round 11's window, and its result is triaged at round end. It reads only where the train log lives (ruling C9). Carry: R11-CLOSEOUT-CLEANUP

## Friction

none
