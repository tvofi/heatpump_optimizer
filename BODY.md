Every commit now names the session that wrote it, a reviewer's verdict names the session that reviewed, and one program, `tools/ci/seats.py`, compares them.

Step 1b of R13-GATE-writer-reviewer, first of two pull requests: names and the count. Nothing calls the program to refuse; the second pull request does that, with its own approval.

- **The name.** `.claude/hooks/session-start.sh` puts a 12-digit hash of the session's random id behind the seat's git name (`hpo-fixer 0123456789ab`), at each session start and at the end of `--env-lines`. It writes only in a cloud seat's box or where git is configured with the seats' address, so a contributor's clone gets nothing.
- **The tools** that commit under a fixed name (`delivery_row.sh`, `handoff_push.sh`, `pr_args.sh`, `remerge_main.sh`, `hpo_exec.sh`) get it from one sourced file, `tools/audit/seat/seat_name.sh`, which asks `seats.py name`; the hook does too. `update_pr.sh` compares its merge's author with the name that merge used; its unused `G` is gone.
- **No tool stops over a name.** When `seats.py` is absent, fails (a wrong `HPO_SEAT_ID` included), prints no such name or has not answered after about five seconds, the name is the plain base and one `seat name:` line on stderr says why. The work goes on and the count reads that commit as `missing`. The hook says the line on stdout as well, since a session does not see a hook's stderr. A program asks once and keeps the answer, so `update_pr.sh`'s check cannot refuse what its own merge used.
- **The verdict** carries `Seat: <hash>`, printed by `seats.py me`, or `Seat: <hash> helper`.
- **The comparison.** `seats.py ask <pr>` answers `none`, `same`, `missing`, `helper`, `pass` or `unread`; `seats.py report --since <time>` counts every merge to main, with `fork` and `older` apart. `report` takes a date or a time and refuses anything else, a commit included. An answer from GitHub that is no JSON or lacks a field counts as a failed read, `unread`, and does not end the report. The first line of a verdict is read by `proof_watch.py`'s `parse_verdict`, the one reader, and its self-test reads the approver's identity by the same file's `verdict_allowlist`: `agreement.mjs` refused the copies this branch held before.

It catches a mistake, not a seat that lies about its session. Whether a helper's review counts is the owner's to decide later; `helper` is only counted here.

Alternatives refused in the design: a hash per job text (one session with two jobs would show two), a line in the commit message (ruled out on 22 October), and the hash in `cloud-setup.sh` (a later session's box would show an earlier session).

## Approval

Pending, under mandate 7995383668 after the review. Text a seat must follow:
- `dev/governance/roles/fix-review.md`: the `Seat:` line, its `helper` form, `Carried from <sha40>`, and that a reviewer never merges main into the head;
- `dev/governance/roles/standing-merge.md`: the daily `seats.py report --since <time>`, until #3394 ends it;
- `dev/programme/HANDOVER.md`: the name with its hash and what it is, that the relay and the train start from a session's shell, and what to do when no name or no hash was set;
- `tools/policy/platform_antigravity.md`: an Antigravity seat gives `HPO_SEAT_ID` and clears both session ids it may have inherited;
- the texts `tools/audit/seat/cloud_dispatch.py` and `tools/audit/seat/agy_dispatch_brief.py` write for a seat say the same.

Code-owned, not policy text: `.claude/hooks/session-start.sh`, `.github/workflows/governance.yml`, `tools/ci/seats.py`, `tools/ci/seats_selftest.py`.

## Head

`4a46bc9b7c29496f5265834c49b9b8882b1ab7f8`, one commit on `ece06625818b6ac1cb14f3886a2c6616140e952d`, which has main at `8eef4ff1b8be7808075df70a4a96b467a687d698` merged in. Main has moved by two pull requests since; `git merge-tree` against `080843615d90567e9709fc13e88368f4169f3285` is clean, with `tests/closures.json` resolved by its driver.

The commit changes three files: the hook's and `governance.yml`'s record step's copy of a line to stderr now goes through the open descriptor, not `tee /dev/stderr`, which reopens its path and truncates a file behind it; `seat_name.sh` reads at most 200 characters of the first line and its fake has an `empty` and a `rubbish` case; the hook's self-test has the checks for both.

Run at this head, 0 failed: `session-start.sh` (69), `seats.py --self-test` (202), `pr_args.sh --self-test` (332), `open_pr.sh --self-test`, `update_pr.sh --self-test`, `handoff_push.sh` (16), `delivery_row.sh` (10), `hpo_exec.sh` (9), `selftest_scope.py --self-test` (188), `policy_lint.mjs`, `selftest_wiring.py --check`, `bare_array.py`, `shell_hazard.py`, `tests/structure.py`.

Not run at this head: the gate, `prepr.sh --self-test` and the other self-test steps below; the changed `governance.yml` step was not run in Actions.

Run at `ece06625818b6ac1cb14f3886a2c6616140e952d`, 0 failed: `prepr.sh --self-test` (637 checks), `remerge_main_selftest.py` (11), `ci_predict.py --self-test`, `selftest_wiring.py`, `prelude.py` and `throwaway_git.py`.

Run at `ea8c287663dbf14a4c8341aa8b6f5db97276a758`, 0 failed: `pr_args.sh --self-test` (332), `open_pr.sh --self-test`, `bus.sh --self-test` (312), `bare_array.py`, `shell_hazard.py`. The two commits after it build `seats_selftest.py`'s repository with `tests/throwaway_git.py`, whose check refuses a raw `git init`, and record that read.

Run one commit before `ea8c287663`, each to its end and 0 failed: every other self-test step of `governance.yml` whose recorded closure holds a file of this diff (`tools/ci/selftest_scope.py` names them), `session-start.sh` (59), `handoff_push.sh` (16), `delivery_row.sh` (10), `hpo_exec.sh` (9), `cloud_dispatch.py`, `cloud_relay.sh`, `merge_train.py` and `train.sh` among them.

Also passed at the earlier heads: `tests/structure.py`, `policy_lint.mjs` with and without `--budgets`, `brief_lint.mjs`, `agreement.mjs`, `rules_sync.mjs --check`, `selftest_wiring.py --check`, `ref_privacy.py --check`, `throwaway_git.py --check`, `codeowners_gap.py --check`, `machinery_ratchet.py --check`, `field_coverage.mjs`, `check-wave-script.mjs`, `fold_ledger.py check`, `policy_lint_mutants.mjs`; `ci_predict.py` predicts no red. No budget is raised.

`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` ran at `8441368bd0e7cb99ecd16de4864150a511b5a456` as `MODE: FULL` (a file under `tools/ci/` changes the gate itself). Every script passed but `tests/typing_ruler.py`, which reads 29 mypy errors in `custom_components/` against a recorded 0. In a clone of the merge base in the same box its output is the same to the line, and this branch changes nothing under `custom_components/`, so the red is not this branch's. The commits after it, up to `ece0662581`, change `seat_name.sh`'s fake for the self-tests, three self-tests and the recorded read sets of the self-test steps; the one test script whose recorded reads hold those files, `tests/class_ratchet.py`, passes at `ece0662581`, and so does `tests/structure.py`. `selftest_scope.py precheck` traced the eight steps whose own script this branch changes: 0 refusals.

Seen in the same box at the merge base, in the one run made there, and not at `ece0662581`: `bus.sh --self-test` fails `a dead holder's lock is taken over and released`.

## Mutation proof

Each change undone alone in a clone of this branch, and the self-test that goes red:
- `seat_name.sh` leaves no name after a failure, or says nothing: `delivery_row.sh` fails its three checks `with a seats.py that is absent / fails / slow the row is committed as tvofi, and one line says so`.
- `seat_name.sh` returns the failure to its caller: the same three, which run under errexit.
- `seat_name.sh` without its time limit: `hpo_exec.sh` fails `no hash to give (slow): the command runs as tvofi`.
- The hook with `tee /dev/stderr` again: `stderr appended to a file keeps the file's line, and gets the name's line` and `a closed stderr leaves the hook's own bytes` fail (67 passed, 2 failed).
- `seat_name.sh` without its shape rule: the four checks of `empty` and the four of `rubbish` fail (61 passed, 8 failed).
- The hook without its line on stdout: four checks `... and says so once on stdout and once on stderr, in seconds`.
- `remerge_main_selftest.py` without `seat_name.sh` in its copy: 7 of its 11 checks.
- `platform_antigravity.md` names the second copy of `hpo_exec.sh` again: `seats.py` fails `names one wrapper, with no other session's id`.
- `report` takes any text for its time: `seats.py` fails `is no time: a usage error, nothing read`, a commit's sha among the texts.
- `attempt` without the misshapen answers: `seats.py`'s self-test ends in an error.
- `seats.py`: its self-test takes out each of its named rules in turn and requires a check to go wrong.

The checks of the names themselves (`update_pr.sh`'s author check, the merges, the claims commits, the row, `--env-lines`) are the earlier head's and pass unchanged here; their mutants were run at `f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf`.

## Null control

- At main `tools/ci/seats.py` does not exist and the tools commit as plain `tvofi`: `git grep -n 'GIT_AUTHOR_NAME=tvofi' origin/main -- tools/audit/seat`.
- Without a session id every tool keeps the name it has today (a check in `delivery_row.sh`, `handoff_push.sh`, `pr_args.sh`, `hpo_exec.sh` and the hook), says nothing about it, and a contributor's clone gets no name.
- `seats.py ask` on six merged pull requests (4967, 5021, 5041, 5048, 5051, 5054), all made before this: five `missing`, and `pass` for 5054, which only bots wrote.

## Figures

none

## Red checks

none

## Forward-carry

The approval's ten notes on the design. Built here: 1 (the second copy of `hpo_exec.sh` is no longer named), 2 (a commit is older only when neither name has a hash), 3 (a verdict without a `Seat:` line answers `missing` beside one that has it), 4 (a failed or misshapen read is tried once more, then counted `unread`), 6, 7, 8 and 9. The rest, and what this box could not see, goes to the second pull request, `tools/ci/seats.py`:
- Note 5: nothing in the repository clears a session's id on the way to `update_pr.sh` or `remerge_main.sh`, so the relay and the train carry the id of the shell that starts them. How they are started on the owner's machine is not visible here; `HANDOVER.md` now says to start them from a session's shell. The first daily `report` shows it. Carry: R13-GATE-writer-reviewer
- Note 10: whether an independent verdict is enough beside a helper's at the same commit goes to the owner with the open question on helpers. Carry: R13-GATE-writer-reviewer
- To be seen on a local machine: that an Antigravity seat can give its conversation's id in its first command, and that a local seat's git is configured with the seats' address. Otherwise its commits read `missing` and the count does not end. Carry: R13-GATE-writer-reviewer

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
