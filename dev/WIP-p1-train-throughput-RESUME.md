# p1-train-throughput RESUME: R11-TRAIN-THROUGHPUT part 1 fixer (written 2026-12-06 before reboot)

WIP ref: origin `handoff-wip/r11-train-throughput-p1`. Code head = 5cc664645e25da055ac48ac4a2b3ec595a284b3f. The ref's tip adds one
commit carrying only this file as dev/WIP-p1-train-throughput-RESUME.md. DROP that commit before the real handoff
(the handoff branch is 5cc664645e, not the WIP tip).
Branch fix/r11-train-throughput-p1, base origin/main 66f542ec14; worktree /Users/timmalmstrom/hpo-orch/r10s6/wt/fix-r11-train-throughput-p1
(identity pinned per-worktree to tvofi <70032254+tvofi@users.noreply.github.com>). If the worktree is gone:
  git -C /Users/timmalmstrom/heatpump_optimizer fetch origin && git -C /Users/timmalmstrom/heatpump_optimizer worktree add -b fix/r11-train-throughput-p1 /Users/timmalmstrom/hpo-orch/r10s6/wt/fix-r11-train-throughput-p1 5cc664645e25da055ac48ac4a2b3ec595a284b3f
  then: git -C /Users/timmalmstrom/hpo-orch/r10s6/wt/fix-r11-train-throughput-p1 config --worktree user.email 70032254+tvofi@users.noreply.github.com (and user.name tvofi; needs extensions.worktreeConfig)
Scratch (body draft body.md, mutant drivers, results): /Users/timmalmstrom/hpo-orch/r10s6/r11/local-reports/r11-train-throughput-p1-scratch/

## Passed (at 5cc664645e)
- python3 tools/audit/seat/postmerge.py --self-test: 70 checks, 0 failed (8 new mutants killed)
- python3 tools/audit/seat/beat_jobs.py --self-test: 290 checks, 0 failed (postmerge_relay_all killed)
- python3 tools/audit/seat/merge_train.py --self-test: 929 checks, 0 failed (null, detached worktree)
- merge_train hand mutants (mutants.out): drop_defer, q_is_train_state, preapprove_before_push, history_ignored, hold_logged_every_refresh: all KILLED by their named check
- merge_train diff-drawn mutants (mutants2.out): 2171_LINE_REVERT, 2197_STMT_DEL, 5520_STMT_DEL: KILLED (TypeError/NameError crash)
- archscore --diff 66f542ec14: dS +0.0000 NULL; tests/structure.py: STRUCTURE RATCHET PASSED; tests/doc_claims.py: ALL 449 checks PASSED
- Scoped gate: MODE: SCOPED -- 2 script(s) run (doc_claims, entities); env_drift --claims-only ok, closure selftest ok; entities.py was RUNNING at reboot: result UNKNOWN.

## Owed, in order (run from /Users/timmalmstrom/hpo-orch/r10s6/wt/fix-r11-train-throughput-p1)
1. Scoped gate under the lease (label fixer-r11-train-throughput-p1; take/renew per gate-scoping.md, e.g. python3 tests/gate_lock.py renew --label fixer-r11-train-throughput-p1):
   HPO_GATE_LOCK_LABEL=fixer-r11-train-throughput-p1 GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh
2. Scoped prepr on the committed head:
   PREPR_SKIP_CLOSURES=1 MUTANT_CMD="bash -c 'python3 tools/audit/seat/postmerge.py --self-test --no-mutants && python3 tools/audit/seat/beat_jobs.py --self-test --no-mutants'" bash tools/pr/prepr.sh /Users/timmalmstrom/hpo-orch/r10s6/r11/local-reports/r11-train-throughput-p1-scratch/body.md
   Disposition survivors under `## Unpinned sites` (merge_train lines: killed by the hand/diff mutants above; beat_jobs_selftest lines are fixture lines).
3. Fill body.md placeholders HEADSHA, DATEU (date -u), MTMUTANTS (mutants.out + mutants2.out lines), MTSELF (929 checks, 0 failed), GATE, PREPR, UNPINNED;
   add the o1-p1-format note (an overlay record's keys are a subset of v1, so it drains under p1, pinned by the --defer record-keys check).
4. git push origin 5cc664645e25da055ac48ac4a2b3ec595a284b3f:refs/heads/handoff/r11-train-throughput-p1   (or HEAD if new fixes were committed)
   bash tools/audit/seat/body_push.sh r11-train-throughput-p1 /Users/timmalmstrom/hpo-orch/r10s6/r11/local-reports/r11-train-throughput-p1-scratch/body.md
5. Release the gate lease (python3 tests/gate_lock.py, release subcommand); SendMessage main with handoff SHA, body SHA, test/mutation results;
   note roster group R11-TRAIN-THROUGHPUT is missing from handoff/audit-r11-roster, and the by=board-a2d10ec8 producer finding goes to the board seat's brief.
