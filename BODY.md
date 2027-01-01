Every commit now names the session that wrote it, a reviewer's verdict names the session that reviewed, and one program, `tools/ci/seats.py`, compares them.

Step 1b of R13-GATE-writer-reviewer, first of two pull requests: names and the count. Nothing calls the program to refuse; the second pull request does that, with its own approval.

- **The name.** `.claude/hooks/session-start.sh` puts a 12-digit hash of the session's random id behind the seat's git name (`hpo-fixer 0123456789ab`), at each session start and at the end of `--env-lines`. It writes only in a cloud seat's box or where git is configured with the seats' address, so a contributor's clone gets nothing.
- **The tools** that commit under a fixed name (`delivery_row.sh`, `handoff_push.sh`, `pr_args.sh`, `remerge_main.sh`, `hpo_exec.sh`) ask `seats.py name tvofi`. `update_pr.sh` compares its merge's author with the name that merge used; its unused `G` is gone.
- **The verdict** carries `Seat: <hash>`, printed by `seats.py me`, or `Seat: <hash> helper`.
- **The comparison.** `seats.py ask <pr>` answers `none`, `same`, `missing`, `helper`, `pass` or `unread`; `seats.py report --since <time>` counts every merge to main, with `fork` and `older` apart.

It catches a mistake, not a seat that lies about its session. Whether a helper's review counts is the owner's to decide later; `helper` is only counted here.

Alternatives refused in the design: a hash per job text (one session with two jobs would show two), a line in the commit message (ruled out on 22 October), and the hash in `cloud-setup.sh` (a later session's box would show an earlier session).

## Approval

Pending, under mandate 7995383668 after the review. Text a seat must follow:
- `dev/governance/roles/fix-review.md`: the `Seat:` line, its `helper` form, `Carried from <sha40>`, and that a reviewer never merges main into the head;
- `dev/governance/roles/standing-merge.md`: the daily `seats.py report`, until #3394 ends it;
- `dev/programme/HANDOVER.md`: the name with its hash and what it is, and that the relay and the train start from a session's shell;
- `tools/policy/platform_antigravity.md`: an Antigravity seat gives `HPO_SEAT_ID`;
- the texts `tools/audit/seat/cloud_dispatch.py` and `tools/audit/seat/agy_dispatch_brief.py` write for a seat say the same.

Code-owned, not policy text: `.claude/hooks/session-start.sh`, `.github/workflows/governance.yml`, `tools/ci/seats.py`, `tools/ci/seats_selftest.py`.

## Head

`f6b9e7ec9b6e6ec9cd2055e1e032cf17511a8daf`, with main at `8eef4ff1b8be7808075df70a4a96b467a687d698` merged in.

Run at this head:
- `seats.py --self-test` (183 checks), `session-start.sh --self-test` (42), `handoff_push.sh` (13), `delivery_row.sh` (8), `hpo_exec.sh` (6), `pr_args.sh` (324), `agy_dispatch_brief.py` (10), `cloud_dispatch.py` (273): 0 failed.
- `python3 tests/structure.py`, `node tools/policy/policy_lint.mjs --budgets`, `node tools/policy/brief_lint.mjs`, `node tools/policy/policy_lint.mjs`: pass. No budget is raised.

`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` ran at `3adb90bdb66310198b008d82052c21204c821e82`, one commit earlier, as `MODE: FULL` (a file under `tools/ci/` changes the gate itself). Every script passed but `tests/typing_ruler.py`, which reads 29 mypy errors in `custom_components/` against a recorded 0. On untouched main in the same box it also reads 29, with the same number in each of the same four modules (`config_flow.py` 13, `services.py` 10, `assistant_flow.py` 4, `repairs.py` 2), and this branch changes nothing under `custom_components/` or `tests/`, so the red is not this branch's. The commit after it changes two lines of two self-tests (a pipe that can close early, which the shell-hazard check refuses); both self-tests were run again.

## Mutation proof

Each change undone alone in a clone of this branch, and the self-test that goes red:
- `update_pr.sh`, the line marked `# mut:updauthor` compares with `tvofi` again: `pr_args.sh --self-test` fails `update_pr: a head under this seat's name passes, with a session id and without one`, `update_pr: a head under the bare name, another session's or another person's is refused`, and every arm whose update must reach its push.
- `handoff_push.sh`, `WHO=tvofi`: fails `the update's merge names this session's hash as author and committer` and both claims-commit checks.
- `delivery_row.sh`, `who=tvofi`: fails `a head without its row gains exactly one commit, adding only that row, as tvofi and this session's hash` and `no name, no commit`.
- `hpo_exec.sh`, the author name fixed again: fails `HPO_SEAT_ID puts the conversation's hash behind both names`.
- `session-start.sh`, `--env-lines` without the name: fails `--env-lines, which a seat evaluates in each call, ends with the hash`.
- `seats.py`: its self-test takes out each of its named rules in turn and requires a check to go wrong. `mutant_run.py` over every mutant it draws in `seats.py` leaves 7 alive, none of which a check could tell from the original by its answer: the import path's position, 100 or 101 rows a page, a split limit above the one separator, two `flush` arguments, the help text's line, and the line no run reaches after the retry loop. The self-test is run with its summary line required, as the workflow step does.

## Null control

- At main `tools/ci/seats.py` does not exist and the tools commit as plain `tvofi`: `git grep -n 'GIT_AUTHOR_NAME=tvofi' origin/main -- tools/audit/seat`.
- Without a session id every tool keeps the name it has today (a check in `delivery_row.sh`, `handoff_push.sh`, `pr_args.sh`, `hpo_exec.sh` and the hook), and a contributor's clone gets no name.
- `seats.py ask` on six merged pull requests (4967, 5021, 5041, 5048, 5051, 5054), all made before this: five `missing`, and `pass` for 5054, which only bots wrote.

## Figures

none

## Red checks

none

## Forward-carry

The approval's ten notes on the design. Built here: 1 (the second copy of `hpo_exec.sh` is no longer named), 2 (a commit is older only when neither name has a hash), 3 (a verdict without a `Seat:` line answers `missing` beside one that has it), 4 (a failed read is tried once more, then counted `unread`), 6, 7, 8 and 9. The rest, and what this box could not see, goes to the second pull request, `tools/ci/seats.py`:
- Note 5: nothing in the repository clears a session's id on the way to `update_pr.sh` or `remerge_main.sh`, so the relay and the train carry the id of the shell that starts them. How they are started on the owner's machine is not visible here; `HANDOVER.md` now says to start them from a session's shell. The first daily `report` shows it. Carry: R13-GATE-writer-reviewer
- Note 10: whether an independent verdict is enough beside a helper's at the same commit goes to the owner with the open question on helpers. Carry: R13-GATE-writer-reviewer
- To be seen on a local machine: that an Antigravity seat can give its conversation's id in its first command, and that a local seat's git is configured with the seats' address. Otherwise its commits read `missing` and the count does not end. Carry: R13-GATE-writer-reviewer

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
