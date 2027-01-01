Fix review: request_changes ece06625818b6ac1cb14f3886a2c6616140e952d hook-empties-files: `tee /dev/stderr` in session-start.sh truncates the file behind stderr; and mutation-vacuous: seat_name.sh's shape check
Seat: 4b459c229bdc

Group R13-GATE-writer-reviewer, step 1b, first pull request. Second review round, delta from f6b9e7ec9b. Base main 8eef4ff1b8. The body's head equals the measured head.

**In short.** B1, B2 and N1 to N5 are repaired as decided, and no realistic fault of `seats.py` stops a tool any more. Two things block, both new in this delta and both small: the hook's new output line can empty a file, the hook itself included, and the rule that handles "rubbish" and "nothing" from `seats.py` has no test.

## Findings that block

**T1. The hook truncates whatever file its stderr is.** `.claude/hooks/session-start.sh` line 146 ends in `| tee /dev/stderr`. `tee` does not write to the open stderr; it opens the path again, with truncation, and does so at every start, also when there is no `seat name:` line to say.

| stderr of the hook | main 8eef4ff1b8 | f6b9e7ec9b | this head |
|---|---|---|---|
| appended to a log that holds a line | line kept | line kept | line lost |
| closed (`2>&-`) | hook file 19534 bytes, unchanged | 23413, unchanged | **hook file 0 bytes**, rc 0, `git status` shows it modified |
| a socket (a child of Node with default stdio, seen here) | not run | not run | `tee: /dev/stderr: No such device or address` at each start, rc 0; the stdout line still comes |

- With stderr closed, bash has the script itself open at descriptor 2, so `tee` empties the hook. The next start then runs an empty hook, rc 0, and says nothing: no name, no driver, no guard. It happened in this review's own worktree before it was understood.
- A closed stderr is rare. A log that is appended to is not. Neither occurs in the self-test, which gives stderr a fresh file.
- Repair, tried here in a clone: `| while IFS= read -r l; do printf '%s\n' "$l"; printf '%s\n' "$l" >&2; done`. The log keeps its line, the hook stays whole, the hook's self-test reads 59 passed, 0 failed. Add a check with stderr appended to a file that already holds a line.
- Again: `echo x > l; CLAUDE_ENV_FILE=e HPO_SELFTEST_NO_GUARD=1 bash .claude/hooks/session-start.sh >/dev/null 2>>l; cat l`, in a throwaway clone.
Carry: R13-GATE-writer-reviewer

**T2. No test holds the rule for an answer that is no name.** The body says a `seats.py` that "prints no such name" gives the plain base. With that rule of `seat_name.sh` taken out (`elif [[ $got =~ ... ]]` made `elif true`), the self-tests of `delivery_row.sh`, `hpo_exec.sh`, `handoff_push.sh` and the hook all stay green. `seat_name_fake` offers only `absent`, `fails` and `slow`, so no other caller's test can see it either.
- The rule matters: without it, a `seats.py` that exits 0 with nothing gives an empty name, and `git commit` under `hpo_exec.sh` stops with `empty ident name`, rc 128. That is the stop B2 was about.
- The rule as written works (table below). Only its test is missing.
- Repair: a fourth and a fifth case in `seat_name_fake`, `empty` and `rubbish`, in the loop of at least one caller.
Carry: R13-GATE-writer-reviewer

## Notes, none of which blocks

**N7. A very long line from `seats.py` still stops the caller.** `seat_name.sh` reads the first line whole. 400 MB without a line break: fallback after 16 s. A `seats.py` that wrote without a break for 2 s: bash ends with `xrealloc: cannot allocate`, rc 2, the command not run. Not a likely fault. `read -r -n 200` removes it; worth doing with T2.
Carry: R13-GATE-writer-reviewer

**N8. One unstable check.** In one of two whole runs of `open_pr.sh --self-test` at this head, `open_pr: its merge of origin/main installs the claim-file and ledger merge drivers first` failed. That run shared four cores with other suites; the second run was green, and so were the same checks run by `pr_args.sh` and `update_pr.sh`. The cause was not looked for, and it was not run at main.
Carry: dismissed: seen once under load, not tied to this diff

**N9. The last nine commits of this branch carry plain `hpo-fixer`.** Their trees hold `seats.py`, so by its rules this pull request will itself read `missing` if the daily `report` reaches back to its merge.
Carry: dismissed: one explained line in the first report

## The prior findings

| item | state | how it was seen |
|---|---|---|
| B1 | repaired | `remerge_main_selftest.py` rc 0; without `seat_name.sh` in its copy 7 checks fail |
| B2 | repaired, but for T2 and N7 | the table below |
| N1 | repaired | a full sha, `ece0662`, `1234567`, `now`, `nonsense` and an empty text refused, rc 2; a date, and a time with `Z`, taken. Eight digits that form a date (`20270101`) are taken as one |
| N2 | repaired | no JSON, no field, a list, a text or null in place of a record: each `unread`, nothing leaves `attempt` |
| N3 | repaired | both ids cleared in both texts |
| N4 | repaired | the second copy named again, or the remote id left in, in `platform_antigravity.md`: `seats.py --self-test` red each time |
| N5 | repaired | `HANDOVER.md` says what to do with a `seat name:` line and with no name |

## The fallback under attack

Through `hpo_exec.sh`, and through `seat_name` itself under `set -euo pipefail`; part of the cases again under `set -E` with an ERR trap.

| `seats.py` | name | lines said | the work |
|---|---|---|---|
| absent; a directory; a syntax error; rc 3 | plain | 1 | runs |
| right name but rc 3 | plain | 1 | runs |
| hangs; hangs, ignores TERM and has already printed a name | plain | 1 | runs after about 6 s |
| exits 0 with nothing; an empty first line | plain | 1 | runs |
| binary rubbish; a short hash; another base; `$(...)` in the name | plain | 1 | runs, nothing executed |
| kills itself | plain | 1, and bash's own `Killed` line | runs |
| leaves a child behind; reads stdin; no line break at the end | with hash | 0 | runs |
| no temporary directory; no python3 | plain | 1 | runs |
| endless line | none | 0 | stops: N7 |

The hook: rc 0 in every case tried. It waits at most the same few seconds.

## Mutants

Each alone in a clone of this head. Red: no line on stderr (3 checks), failure returned to the caller (3), no time limit (1), `report` taking any text (7), `attempt` without the misshapen answers (ends in an error), the hook's line not on stdout (4), `update_pr.sh` without its author check, and the three in the table of prior findings. Green: the shape check, in four suites (T2). The body's list of mutants is true as far as it goes.

## Merge, body, carries

- Main 8eef4ff1b8 is merged in. Main has moved by two pull requests; `git merge-tree` against 080843615d is clean, with `tests/closures.json` resolved by its driver.
- The body is true at this head where it was tested, but for "No tool stops over a name" in the extreme case of N7; the case "prints no such name" is true but untested (T2). `policy_lint.mjs --pr-body`: 0 errors; the red history was not read here.
- Every carry is routed. The three own-group carries go to the second pull request, a split the plan names, or wait for the owner.
- No path of a box in the added lines. No budget, version or claim file is touched.

## Policy text

Sound, and they match the code: a seat's commits carry a hash the hook sets, which it never overwrites with the plain name; a `seat name:` line means commit on; a reviewer adds `Seat: <hash>` and never merges main into the head; the merge seat runs `seats.py report --since <time>` daily and reports each line but `pass`; an Antigravity seat gives its own id and clears both inherited ones.

## What was run

- At the head, rc 0: the self-tests of `seats.py`, `remerge_main`, `hpo_exec.sh`, `delivery_row.sh`, `handoff_push.sh`, `update_pr.sh`, `pr_args.sh`, `open_pr.sh` (second run, N8), the hook, `agy_dispatch_brief.py`, `cloud_dispatch.py`, `app_push.sh`, `cloud_relay.sh`, `selftest_scope.py`; `selftest_wiring.py --check`, `throwaway_git.py --check`, `agreement.mjs`, `policy_lint.mjs` with and without `--budgets`, `rules_sync.mjs --check`, `structure.py`, `class_ratchet.py`.
- Also rc 0: 43 further self-test steps of `governance.yml` whose recorded closure holds a file of this diff, each by its own `run:` text, `ci_predict.py`, `bus.sh` and the merge train among them. `prepr.sh --self-test` did not end: cut off after 25 minutes with 294 checks ok and 0 failed, so the 637 of the body are not confirmed.
- `structure.py`, `class_ratchet.py` and `policy_lint.mjs` were run again in a fresh clone, since T1 had emptied the hook in the first worktree.
- Not run: the gate and the mutation table (cited from the body), `report` on a real period, the tools against GitHub, anything on a local machine or under bash 3.2.
- The attack scripts were made by this reviewer and are not committed; the tables say what each did.
