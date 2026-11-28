R11-NO-READ-BUILDERS-C: part C of the approved R11-PRE-NO-READ-BUILDERS design (note 9edf64948f section C, carried unchanged into de4e49ddc1), with its fixer notes [paths], [P1] and [c-deferred]. The new instrument is `tools/audit/seat/session_yield.py`. It reads the transcripts `token_ledger.sessions()` yields (#3906, merge 8f22a3b284), subagent files included, and writes nothing. It prints three things: loads per rule (card E11-N-RULE-YIELD); each instrument refusal by exit status, with its outcome `fix`, `override` or `nothing`, beside the structural scope rows `usage`, `crash`, `not-run`, `killed`, `deferred`, `unread`, `masked` and `marked at exit 0` (card E11-N-INSTRUMENT-YIELD); and a run line per Workflow call (card E11-N-GATE-CAUSE's run line). A class given no directory prints `NO-READ`, never 0.

Brief carries:

- Carry 0: implemented. Part C is built in this diff. [paths] is written in `dev/audit/yardstick/round11/EVALUATION.json`: E11-N-INSTRUMENT-YIELD's `paths` is `tools/audit/seat/session_yield.py`. E11-N-GATE-CAUSE's `paths` is `tools/audit/seat/roster_lib.py`, `tools/audit/seat/loop_ledger.py`, `tools/audit/seat/round_metrics.py` and `tools/audit/seat/session_yield.py`, in place of `tools/ci/gate.py`, which #3696 (part D, merge 8751943e17) left unchanged (`git diff --stat 8751943e17^1 8751943e17`). No card is recorded `merged` here; that is the orchestrator's, at this merge. E11-N-RULE-YIELD's `paths` is not touched, because the design names no change to it.

Outside the new file, the diff touches three things:

- **`tools/policy/role_pack.py`.** The `check` refused a byte-equal frame given twice only by size (`the framed text exceeds the files it frames`). That held only while `INSTRUMENTS.md` stayed shorter than `fixer.md` plus the entries framed from it. This diff's first `INSTRUMENTS.md` entry (336 characters) broke the self-test: `the contract framed twice (each copy byte-equal): not refused`, which `session-start.sh --self-test` and prepr's `hooks` step both carry. The rule now refuses the duplicate by path (`<path>: framed N times`). The size rule is gone, because a duplicate was the only pack it could refuse: every other frame must be byte-equal, or equal to the entries for `INSTRUMENTS.md`. CI grades this file with the base's copy (`ci_predict.py`: `policy_lint.mjs --hooks` and `field_coverage.mjs` REFUSED by the base's copy). The entry is therefore cut to 199 characters, inside the base copy's slack. Measured by inserting padded entries into `INSTRUMENTS.md` at a59a1b0d9a: base `role_pack.py --self-test` passes at 290 characters and fails at 320. So no split is needed. The next `INSTRUMENTS.md` growth past that slack is refused only by this fix's path rule.
- **`tools/audit/seat/ref_privacy.py`.** `PUSHERS` registers `session_yield.py` as `fixture`. It reads a transcript's push commands as text and runs no git.
- **`tests/closures.json`.** `entities.py`'s inert read of the new file, written by `tools/pr/ci_predict.py --apply-inert`.

Choices the design left open, and why:

- **Instrument identity.** A run of an instrument is the simple command's command word, or an interpreter's script argument (`python3 -I tools/x.py`, `bash tools/x.sh`), past leading assignments and wrappers (`env`, `timeout N`, `nohup`, ...). The design's "named as a word" alternative lost: on this seat's own transcript it read every `sed`, `grep` and `cat` of a tools file as a run, so 26 calls were masked and 9 were marked (the measurement before the change, by the same command as the figure below).
- **Wait codes ([c-deferred]).** 75 is deferred for every instrument. Exit 3 is deferred only for the four instruments that declare it as a wait: `merge_pr.sh` (WAIT-EXHAUSTED), `merge_train.py` (`classify` WAIT), `record_row.py` (`--automerge-check`, a required check not yet complete) and `toolchain.py` (PROMOTE-HELD). These come from the note's enumerator `git grep -n -E "WAIT|return 75|exit 75" -- tools .claude/hooks` at a59a1b0d9a, read against each instrument's page. Exit 3 is not universal: `gate.py`'s exit 3 is RATE-LIMITED, a failure (`merge_train.py:394`), and `ref_privacy.py`'s exit 3 is a refusal class.
- **Report-by-exit instruments.** `postmerge.py` exits 1 when something is owed, and `mutant_run.py` exits 1 on a survivor in a diff run (`instruments/mutant_run.py.md`). Both are read as refusals. That is the design's rule (exit status, never wording), and each row's carried first `refus` line tells them apart.
- **OVERRIDES.** The note's seed `git grep -n -E "ALLOW_|--force|--no-verify" -- .claude/hooks tools/pr` prints only three worktree-cleanup `--force`s at a59a1b0d9a. The list is therefore the seed's three literal forms: an `ALLOW_` word, `--force*` and `--no-verify`.
- **Workflow status, measured.** A task notification lands in the transcript as a `queued_command` attachment whose `<tool-use-id>` is the call's own id. That was measured on this session's own background subagent and background Bash, and the status is matched on that id. No Workflow call was run (none was authorized), so the Workflow `tool_use` input shape (`name`, `scriptPath`, `script`) comes from the tool's schema, not from a transcript.
- **Outcome `fix`** needs an Edit, Write or `git commit` between the refusal and a passing re-run, as the design says. An edit made through a Bash heredoc counts as none, so the refusal reads `nothing`. The real-transcript figure below shows exactly that row.

## Head

The code head is 40bb2b683dda910e6c2d875f7dbc198d2a3a2605. The merge base is a59a1b0d9ac782fabbe01eb84f4d4ff5a17aee43 (origin/main at measurement, 2026-11-28T18:46Z UTC).

## Mutation proof

Hand mutants, each one line changed and then `python3 -I tools/audit/seat/session_yield.py --self-test`, restored afterwards. Each turns rc 0 into rc 1:

- the non-zero test (`classify(...) if rc` changed to `if rc and False`): `FAIL refusals by exit status: ...`;
- each structural arm turned off. `usage` fails `refusals by exit status`, because the argparse plant becomes a refusal. `crash`, `not-run` and `killed` fail the same way. The `deferred` arm is narrowed two ways: dropping 75 alone, or dropping the declared codes alone. Each fails `refusals by exit status` and `structural rows`;
- `masked` turned off; the hook-denial parse; the marker (`marked at exit 0` changed to `pass`); the load count; the interpreter's script argument; the `NO-READ` print; the Workflow status match;
- the outcome classifier: `override` changed to `nothing` fails `app_push's REFUSE then a git push carrying an ALLOW_ token reads override`. Dropping `and edited` from `fix` fails `bus.sh's ... re-run passing with no edit between, it reads nothing, not fix`.

All 16 are killed. The driver is a scratch probe outside the tree, `mut.py` with sha1 6a002078e460fda6ad27875a03e97bf7f7100855 (a fixer's probe, `fixer.md` step 18).

role_pack: deleting the new `framed N times` line makes `python3 -I tools/policy/role_pack.py --self-test` print `FAIL mutant refused by its rule -- the contract framed twice (each copy byte-equal): not refused` and `34 passed, 1 failed`. Restored, it prints `35 passed, 0 failed`.

Diff mutants: `python3 tools/audit/seat/mutant_run.py --diff "$(git merge-base origin/main HEAD)...HEAD" --cmd "python3 -I tools/audit/seat/session_yield.py --self-test" --max-mutants 40 --in-place --report-only` gives rc 0 and two lines: `SURVIVED tools/audit/seat/ref_privacy.py:480 STMT_DEL` and `SURVIVED tools/audit/seat/session_yield.py:139 CONST_SWAP whitespace_split False` (see `## Unpinned sites`). Its first run left 10 survivors. Each was killed by the arms of the third commit, or removed: an equivalent `return None` was dropped, and the `i > 0` bound was rewritten so that a relative path drives it.

## Unpinned sites

- `tools/audit/seat/ref_privacy.py:480` STMT_DEL of the `PUSHERS` statement: the draw's command is `session_yield.py`'s self-test, which does not read `ref_privacy.py`. The registry's reader is `python3 -I tools/audit/seat/ref_privacy.py --check`. Without this diff's entry, at 0eec52ab99, it printed `REFUSE tools/audit/seat/session_yield.py:54: a push site in a file PUSHERS does not name` (prepr's `ref privacy` step). With the entry it prints `0 refused`. Disposition: a value check, pinned by `ref_privacy.py --check`.

- `tools/audit/seat/session_yield.py:139` `whitespace_split = False`: the mutant splits words on characters outside shlex's punctuation-mode word set. No tracked file under `tools/` or `.claude/hooks/` has such a character in its name (`git ls-files tools .claude/hooks | grep -c -E '[^A-Za-z0-9_./~*?=-]'` prints 0). Separators, assignments and the OVERRIDES search (which reads the raw command) read the same either way, so the mutant is equivalent on every instrument path in the tree. Disposition: triage, equivalent on the tracked set, re-checked by that command.

## Null control

- In the self-test's quiet session, an instrument that passes, an untracked `echo REFUSE` at exit 1, a `grep REFUSE tools/pr/push.sh` at exit 0, and a `sed ... tools/pr/push.sh | false` print `refusals 0`, `scope masked 0` and `scope marked at exit 0 0`, with no refusal row. Card E11-N-INSTRUMENT-YIELD's control is that an instrument that refused nothing logs nothing.
- `--since` past every event prints `refusals 0` and every rule load 0, which is the window's control.
- A class given no directory prints `NO-READ`. When both classes are given, the same session reads `local 1, cloud 1`.
- The finder harness: none, because these are owner-directed instrument cards (the design's line). At the merge base the reads do not exist: `git show a59a1b0d9a:tools/audit/seat/session_yield.py` fails (no such path), so the cards' terms read NO-READ there.

## Figures

- self-test: `python3 -I tools/audit/seat/session_yield.py --self-test` prints `session_yield self-test: 22 passed, 0 failed` at the head.
- this seat's own transcript, the companion run on real input: `python3 -I tools/audit/seat/session_yield.py --projects ~/.claude/projects/-home-user-heatpump-optimizer --repo .` at 18:46Z prints:
  - `sessions read local 1, cloud NO-READ`;
  - two loads, `.claude/rules/defect-root-cause.md 1` and `.claude/rules/gate-scoping.md 1` (a Read of `tests/README.md`);
  - `refusals 2 (fix 0, override 0, nothing 2)`: the `pre-bash.sh` denial of a planted `pkill -f`, and this seat's own failing self-test, re-run after heredoc edits (see the `fix` choice above);
  - `scope masked 19`.
- [P1] literal enumerator at the merge base: `git grep -n -o -E "(echo|print|printf)[ (]+f?[\"'][^\"']*[Rr][Ee][Ff][Uu][Ss][^\"']*" a59a1b0d9ac782fabbe01eb84f4d4ff5a17aee43 -- tools .claude/hooks | wc -l` prints 288. Each literal was classified by the exit status of the path that prints it, in a read-only classification pass recorded in scratch, not in the tree: nonzero 170, fixture (self-test or planted text) 64, zero 29, other (mixed paths, progress lines) 25.
  - The 29 printed at exit 0:
    - `.claude/hooks/session-start.sh:86`, `:130`, `:136`;
    - `tools/audit/seat/bus.sh:919`;
    - `tools/audit/seat/cloud_relay.sh:197`, `:323`, `:398`, `:446`, `:725`;
    - `tools/audit/seat/ledger.py:246`, `:310`;
    - `tools/audit/seat/r9_rc_bus_fetchhead.sh:327`;
    - `tools/audit/seat/roster_sync.py:705`;
    - `tools/audit/seat/train.sh:402`;
    - `tools/ci/alert_list_mutants.sh:30`, `tools/ci/selftest_scope_mutants.sh:140`;
    - `tools/ci/selftest_scope.py:1120`, `:1181`;
    - `tools/pr/app_approve.sh:743`, `tools/pr/app_comment.sh:120`, `tools/pr/app_push.sh:601`, `:603`;
    - `tools/pr/gh_comment.py:634`;
    - `tools/pr/merge_main_bot.py:297`;
    - `tools/pr/prepr.sh:1445`, `:5050`, `:5053`, `:5054`, `:5055`.
  - Of these, the marker predicate (`MARKER`) matches seven: `session-start.sh:86`, `:130`, `:136`; `cloud_relay.sh:398`, `:446`, `:725`; `roster_sync.py:705`. They are the static population of the `marked at exit 0` row. The other 22 carry `refus` mid-line and are no marker, so they stay unmarked by design.
  - The `other` class holds 12 literals that exit non-zero on one path and 0 on another: `bus.sh`'s `BUS refused` lines under `watch --post`, and `cloud_relay.sh:510`, `:512` under `pass`. By exit status they read as refusals on the first path and as nothing on the second.
- [c-deferred] enumerator: `git grep -n -E "WAIT|return 75|exit 75" -- tools .claude/hooks | wc -l` prints 249 at the merge base. The declared wait codes it yields are `WAIT_CODES`, listed above.
- scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` prints `MODE: FULL`, because `tools/ci/selftest_closures.json` is a gate file, so no suite script is reproduced locally (`fixer.md` step 5). The instrument step `session-yield`'s reads were recorded by `python3 -I tools/ci/selftest_scope.py record --step session-yield` (files: `session_yield.py`, `token_ledger.py`, `tests/throwaway_git.py`).
- structure ratchet: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- `Architecture score: dS +0.0000` (`python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`, NULL: no production file changes).
- `node tools/policy/brief_lint.mjs` and `node tools/policy/rules_sync.mjs --check` both pass.

## Red checks

none

## Forward-carry

none

## Friction

none
