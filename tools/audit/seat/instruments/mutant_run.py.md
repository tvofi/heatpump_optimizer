# `mutant_run.py`

- `mutant_run.py` — the tracked mutant driver. `--spec mutants.json --cmd
  '<argv>'` takes a list of {name, file, old, new}, runs an automatic NULL
  mutant first (it must print `SURVIVED NULL`; `UNMEASURED NULL` is a command
  red or hung on this host's unedited tree, rc 3, never a kill) and prints one `KILLED|SURVIVED name` line per mutant.
  `--diff <base>...HEAD --cmd '<argv>'` mutates the ADDED Python lines with
  GUARD_OFF, RETURN_DEL, CMP_BOUND, CALL_DEL, CONST_SWAP, STMT_DEL (a whole simple
  statement, however many lines, becomes `pass`) and LINE_REVERT (a 1:1-modified
  line restored to its base text, the fix itself; `HAND-OWED` where that text names
  a module attribute the head removed), the changed lines first so `--max-mutants`
  keeps the revert, and prints one
  `SURVIVED file:line OPERATOR` line per survivor (rc 1; `--report-only` rc 0;
  `--max-mutants N` caps the pass; `--list` prints the mutants without running).
  The per-mutant timeout is measured: 3 x the slower of the killing script's
  `tests/closures_recorded/<script>.json` seconds and this host's baseline, at least 60 s, unless
  `--timeout` or `MUTANT_RUN_TIMEOUT_S` gives one. `--probe --diff <base>...HEAD
  --cmd '<check>' (--spec F | --mutant 'file:line OP')` prints `PROOF` or
  `VACUOUS <name> rule A|B` (A: the check is no file the diff changed; B: it is red
  on the head or on an inert edit), rc 1 on any VACUOUS or SURVIVED, and an advisory
  `rule C` line for a mutant on no added line. `--pin-only REVIEWED HEAD` is rc 0
  when only mutation-autofix's pin commits lie between them.
  Mutants run in a `git archive` copy by default (`--copy-tree`), so a kill
  cannot leave production mutated; `--in-place` writes into the working tree
  under `dev/audit/harnesses/mutant_guard.py` for a command the #363
  `recorded_at` check would fail in a copy. SIGTERM and SIGINT kill the
  command's process group and restore. When: a mutation proof over several
  mutants, or a fixer checking that the group's self-test pins the lines the
  diff adds; `tools/pr/prepr.sh` runs the diff arm report-only when
  `MUTANT_CMD` is set (`--in-place` under `MUTANT_IN_PLACE=1`), and refuses a
  run that measured nothing (rc 2 or 3) rather than reading it as no survivor. Refusal, rc 2, before anything runs: a malformed spec, a
  repeated name, an `old` not occurring exactly once, a target differing from
  HEAD. A survivor is answered in the PR body; an equivalent one under
  `custom_components/` still owes a `survivor_triage` record, and one elsewhere is
  answered under `## Unpinned sites` (`fixer.md` step 2), since
  `tests/mutation_table.py`'s `_TRIAGE_KEY` admits no other prefix. The command's family (its session, its process group, any
  process carrying the run's `MUTANT_RUN_TOKEN` environment mark, and every descendant of
  the driver, which is a child subreaper while the command runs, so a descendant that left
  the session, cleared its environment or was orphaned is still counted) is polled every 0.5 s and SIGKILLed whole, also at the
  command's exit and on a signal, past `--fork-cap` processes (default 256): `FORKCAP name` or
  `FORKCAP file:line OPERATOR`, never KILLED (the cap proves no test pins the
  mutant); a diff run with one exits 1. On a host without `/proc` (macOS) the
  process table comes from `ps -axo pid=,stat=,ppid=,pgid=` and `os.getsid`, and
  the environment-mark leg is absent; with no child subreaper there either, a
  descendant that left the session is not followed. `MUTANT_RUN_PROCFS` names the
  procfs root (default `/proc`); one that does not exist makes any host the macOS
  one. `--self-test` builds throwaway repositories and reads the process table
  with no procfs, through a faked procfs root and through the host's own on every
  host; a case the host cannot run prints one `skip` line with its reason and is
  counted on the `skipped` line above the summary.
