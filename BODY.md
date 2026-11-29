Hotfix for main's red `governance / policy-docs` at 1059c04a (run 46209172498, job 141179044870): `SELF-TEST FAILED Stop .claude/hooks/stop-selfcheck.sh 28 passed, 1 failed`.

**Cause.** The red is a race in the self-test, not a defect in the hook. No merge caused it. `git diff --quiet 6050fc1ffa 1059c04a8b -- .claude/ tests/throwaway_git.sh` exits 0: the hooks are byte-identical between the green run at 6050fc1f (job 141156667466, `29 passed, 0 failed`, same runner git 2.56.1) and the red one. The self-test drives the wired Stop command as `printf '{}' | sh -c "$CMD"` under `set -uo pipefail`. Its third case, `WIRED: no hook anywhere exits 0`, takes the command's `[ -f "$f" ] || exit 0` path, which exits without reading stdin. When the reader exits before the writer runs, `printf` takes SIGPIPE, and pipefail reports the writer's 141 even though the hook returned 0. The case has carried this race since fc6a810eba (2026-10-28). `pre-edit.sh`'s `END TO END: a git that cannot answer fails OPEN` has the same shape and has carried it since d08a56a155 (2026-09-08): with git stubbed out, the hook exits 0 before its `PAYLOAD=$(cat)`. `policy_lint.mjs --hooks` prints only each self-test's last line, so the CI log never named the failing case. The harness's `late` arm named it.

**Fix.** Every hook invocation that a self-test measures now reads its payload from a here-string (`<<<"$payload"`) instead of a pipe. A here-string has no writer process, so the status measured is the hook's own. Other fixes considered and rejected:
- Read stdin first in the wired command (`cat >/dev/null`). That would change production wiring to suit a test, and `pre-edit.sh`'s git-first exit order is deliberate (its header).
- `|| true` on the printf. Under pipefail that would not separate the writer's status from the reader's.
- Retrying the case. That would hide the race instead of removing it.

The other three piped sites (`pre-bash.sh`'s `e2e`, and `stop-selfcheck.sh`'s `e2e` and `e2e_err`) are not exposed today, because each hook drains stdin before its first exit. They were converted too, so the class no longer depends on hook statement order.

## Head

0aeb9100dbbed55dd81d20fbc554b189cc41d30b, on origin/main 1059c04a8b693920217315c9ca6d52fd6fc25990 (2026-11-29T01:43Z).

## Mutation proof

On the head, the `wired()` line of `.claude/hooks/stop-selfcheck.sh` was restored to `(cd "$2" && printf '{}' | CLAUDE_PROJECT_DIR="$3" sh -c "$CMD" >/dev/null 2>&1)` and `bash dev/audit/harnesses/r11_hook_payload_pipe_race.sh . late` was run. Result: `stop-selfcheck: 28 passed, 1 failed`, `FAIL WIRED: no hook anywhere exits 0, never a missing-file error (got 141, wanted 0)`, `RESULT failed_cases=1`. That is CI's failure, byte for byte in the tally. Restored, the same command prints `29 passed, 0 failed` and `RESULT failed_cases=0`.

## Null control

The `plain` arm is the same run with no shim. It prints `RESULT failed_cases=0` at both the base and the head, so the shim alone produces the `late` failures. The `natural` arm's here-string half is the null control for the unperturbed race rate.

## Figures

- base 1059c04a, `bash dev/audit/harnesses/r11_hook_payload_pipe_race.sh <base worktree> late`: `RESULT failed_cases=2` (stop-selfcheck `WIRED: no hook anywhere exits 0` rc 141; pre-edit `a git that cannot answer fails OPEN` rc 141)
- base 1059c04a, `... <base worktree> plain`: `RESULT failed_cases=0`
- head, `... <head worktree> late`: `RESULT failed_cases=0`
- head, `... <head worktree> plain`: `RESULT failed_cases=0`
- `bash dev/audit/harnesses/r11_hook_payload_pipe_race.sh <head worktree> natural 5000` on this container: `RESULT rc141_runs=1` of `RESULT runs=5000` piped; `RESULT herestring_nonzero_runs=0`
- class enumeration rule (every self-invocation of a hook in a self-test, and its stdin source): `grep -nE 'bash "\$0"|sh -c "\$CMD"' .claude/hooks/*.sh`, each hit read with its preceding line (a `\`-continued pipe). It returns 10 hits at the base:
  - Piped in, 6, all converted here: stop-selfcheck.sh `e2e`, `e2e_err` and `wired`; pre-edit.sh `e2e` and the no-git case; pre-bash.sh `e2e`. Only `wired` and pre-edit's no-git case exit before reading stdin, the two the `late` arm fails.
  - Fed `</dev/null`, 3: session-start.sh `unset_out`, `set_out` and the `planner` case. The last one's `| tail -1` makes the hook the writer, inside a `$(...)` whose status is never measured, so it is outside the class.
  - A comment, 1: session-start.sh `GIT_TEST_DATE_NOW`.

  At the head the same rule returns the same sites with no piped-in one.
- `bash .claude/hooks/{stop-selfcheck,pre-edit,pre-bash}.sh --self-test` at the head: `29 passed, 0 failed`, `22 passed, 0 failed`, `46 passed, 0 failed`
- `node tools/policy/policy_lint.mjs --hooks` at the head: `HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`
- scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 2 script(s) run`, `tests/doc_claims.py` SCOPED_DOC, `tests/entities.py` SCOPED_ENT
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 tools/pr/ci_predict.py --apply-inert`: `APPLIED inert_reads tests/harness_headers.py: dev/audit/harnesses/r11_hook_payload_pipe_race.sh`, then `CI PREDICT: no closures, fast, governance or instrument red predicted`

## Red checks

`governance / policy-docs`: red on main at 1059c04a, not on this branch. The root-cause rule asks whether a cheaper detector exists. One does, a static one, and it is not built in this PR. Cost test:
- **Candidate.** A `policy_lint.mjs --hooks` refusal of a piped payload into a hook invocation that a self-test measures, keyed on the enumeration rule in `## Figures`.
- **Standing cost.** Milliseconds per lint run.
- **Benefit.** It would catch a new site at authoring time. The race itself shows about once in 3000 runs, so no dynamic gate cheaper than CI catches it except by luck.
- **Why not built here.** The enumeration returns no piped site at the head, so P(recurrence) depends on someone writing a new one. Two sites were written in about 80 days (d08a56a155 → fc6a810eba), and one main red came from them. That rate is the estimate's basis.
- **Owner.** The build-or-refuse decision belongs to the separate root-cause seat (`defect-root-cause.md`, "in a separate seat").

`--hooks` prints only the tally line of a failed self-test. That diagnostic gap is why the failing case had to be found by perturbation instead of read from the log.

## Forward-carry

none

## Friction

none
