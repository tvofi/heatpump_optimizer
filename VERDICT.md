Fix review: blocked d4f808b49cb3b192098d93a7c77789aedc68562a platform-defect: job_run records the wrapper pid as $BASHPID, which bash 3.2 (the macOS host's /bin/bash) does not set, so every live relay job reads dead

bus-nonce: 5076b68ed80491946e60d8212ff4cde2

## Block

Round 1 of R11-CARRY-RELAY-P12 part 1. The brief's open question is settled: the 78 extra macOS failures are a platform dependence of the new job code, not a host artifact.

- `tools/audit/seat/cloud_relay.sh` `job_run` writes `echo "$BASHPID" > "$jd/pid"`. `BASHPID` was added in bash 4.0. Under bash 3.2 it is unset, so it expands empty and the pid file holds a lone newline. The base `cloud_relay.sh` uses no bash-4 construct, and `pr_args.sh:104` records that macOS's /bin/bash 3.2 runs this tool set. `dev/programme/HANDOVER.md` (near line 509) also carries Darwin/bash-3.2 self-test reds as defects to fix.
- With the pid empty, `job_live` (`kill -0 ""`) is false for every job, and these follow:
  (a) the next pass's `jobs_reap` reaps a running update as "wrapper gone with no status" (rc 1, retry class) and deletes its job dir;
  (b) `job_on` finds no job, so the same PR is launched again while its first update is still running;
  (c) the slot bound counts 0 live jobs, so `HPO_RELAY_UPDATE_SLOTS` binds nothing;
  (d) the slot's tools-tree lock pid is empty, so the next pass's `tools_level` takes the lock over from a running update;
  (e) `job_locks` is empty, so a relay job's lock gets the 900 s bound instead of the 7200 s job bound.
  The design's guarantees (one update per PR, the slot bound, UPDATING on the level, a reap only at the job's end) all fail on the host the relay runs on.
- Reproduction on this Linux runner (bash 5): at the head, unmodified, `cloud_relay self-test: 545 checks, 0 failed`. With only that line changed to `echo "" > "$jd/pid"`, which is what bash 3.2 writes: `545 checks, 6 failed`. The failing rows are the three P12 stall rows ("probe_arm ran with the job live"), the retry-class follow-up, "a PR whose update runs is owed '#<pr> UPDATING ...'", and "once its status is written the next pass reaps it". The self-test's own shim calls `jobs_wait`, which sees no live job, so the reaping pass runs before the stub has started. On a slower host this also reds the earlier rows that read the stub's argument record, which fits the macOS run's first failing row: "a handoff ahead of its PR runs update_pr with branch and code sha (rc=2, want 0)", where rc 2 means the record file is missing. I did not run a real bash 3.2 binary, so the macOS count of 79 is not re-derived here. My emulation shows the mechanism, not the count.
- Repair, for the fixer to choose: a pid read that works in bash 3.2. For example, `p=$(exec sh -c 'echo $PPID')` in the wrapper subshell prints that subshell's pid; on bash 5 here it printed the same value as `$BASHPID` (ev/portable-pid-idiom.txt). The repair should come with a self-test row that fails when the recorded pid is empty: a bash-3.2 null control, for example running `job_run` with the pid source stubbed empty and asserting the job reads live.

## Findings

- Residual: `pr_args.sh`'s new `holdrun` self-test fixture uses GNU `sed -i "$1"`, which BSD sed on macOS reads differently. This is not a new pattern: the base already does the same at `pr_args.sh:955`, `:1057` and `:2135`, so it is not blocking here. Carry: dismissed: the same GNU-sed shape is already at the base (pr_args.sh :955, :1057, :2135); this fixture adds one more site of that self-test pattern and no production line, and the Darwin self-test reds are already listed in HANDOVER.md

## Evidence

- Head reviewed: d4f808b49cb3b192098d93a7c77789aedc68562a, merge base 4fc133a3e5 (review packet). Three-dot diff: 9 files, +517/-149.
- `dev/governance/roles/` is unchanged between the merge base and origin/main (empty diff).
- `git merge-tree --write-tree origin/main d4f808b4...`: rc 0, tree d0bea9291d, no conflict (ev/merge-tree.txt).
- Self-test, `bash tools/audit/seat/cloud_relay.sh --self-test`, at the head on Linux bash 5: `545 checks, 0 failed` (ev/selftest-head-linux.log). With `BASHPID` empty: `545 checks, 6 failed` (ev/selftest-head-bashpid-empty.log).
- Carries: the two Forward-carry items dismissed as "already this group's carries 5-7 / carry 6" are present on `handoff/audit-r11-roster` at 77c3251a00, `dev/programme/rosters/wave-r11-groups.json`, group R11-CARRY-RELAY-P12 `carry` indices 5 (P12 stall instances), 6 (sweep candidates including the HELD-STALE blocked verdict) and 7 (check script prototype). carry_audit at the head: 4 routed, 0 unrouted.
- Mutation re-run (mine): `mut:slotbound` (its line deleted) at the head: `545 checks, 1 failed`, the row "a PR past the slot bound is not launched and is owed QUEUED on the level", as the body states (ev/selftest-mut-slotbound.log). The base 4fc133a3e5 on Linux: `521 checks, 0 failed` (ev/selftest-base-linux.log), against the update seat's macOS `521 checks, 1 failed` at origin/main: the base relay runs under bash 3.2 and the head's does not.
- The figure_lint at the head named 11 figures as resolved and 7 as not verified (git commands). The body's mutation counts other than the one I re-ran are not re-derived here.
- CI: `merge_train.py classify d4f808b49cb3b192098d93a7c77789aedc68562a --pr 4078` last printed `WAIT d4f808b49cb3b192098d93a7c77789aedc68562a pending: gate red: none` (rc 3). The block is on code, so it does not depend on CI.
- VERSION, the manifest version and the RELEASE_NOTES heading are not in the diff.
