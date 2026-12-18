# P-R11-OVERLAYS-ENV-CHECK (round-end proposal, onset 2026-12-16T06:16Z)

Defect: overlays.sh env rows (tick-loop-prepr-skip, orphans-nocontent, gql-reads/wired.sh) read a process's
environment with `ps -wwE` / `ps eww`. On this host's macOS neither prints any environment, and sysctl
KERN_PROCARGS2 returns none either (control: a child started with FOO_TEST=1 -> 0 matches by all three), so
every env row read DOWN on a tick_loop guard.sh had started with that env, and compact_done.sh refused the proof.
The 12-15 11:32Z COMPACT-PROOF passed only with overlays=skipped. Process state (d): preconditions changed.

Prototype (local, overlays/envof.sh, `--self-test` 4 checks: wrapped child read; unwrapped child, stale file
and dead pid refused): the loop is started through `bash -c 'env > procenv/$$.env; exec <loop>'` (guard.sh
start_tick), and the check reads the file only when written at or after the pid's start. wired.sh also skips
churn-guard while its STOP file stands and its pid is dead. Measured effect: overlays check down=4 -> down=0.

Permanent fix: tools/audit/seat/daemonize.py gains `--env-file DIR` writing the child's env keyed by pid,
and the env rows read it; triage at round end.
