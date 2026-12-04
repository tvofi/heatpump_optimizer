R11-CARRY-RELAY-P12 part 1 of 2: carries 0-4, in the shape of the approved design (`design/r11-carry-relay-p12` cbadbd983a, approved by design-verdict e39757f7a7). Carries 5-7 are part 2, dispatched at this handoff, and none is answered here.

- **Carry 3 (and the P12 stall it is one instance of), design section 3a/3b.** `cloud_relay.sh` `handoff_arm` no longer waits on `update_pr.sh`. It first reaps every ended update job (`jobs_reap`) through the old tail, moved unchanged into `job_tail` (BUSY skip, content/retry record, applied body, approve-held-runs, reviewer dispatch), printing `REAPED #<pr> rc=<n> after <s> s`; then launches up to `HPO_RELAY_UPDATE_SLOTS` (default 1) jobs. A job is a `relay-jobs/job.*` directory (fields, start, wrapper pid, output, atomic status). The wrapper (`job_run`) runs outside the relay's process tree and, by `set -m`, in a process group of its own; the update runs in another (`pr_own_group`, as before). A PR with an unreaped job is `handoff-skipped ... #<pr> UPDATING pid=<p> <age>s`; one past the slot bound `QUEUED`. Slot k has tools tree `relay-tools-<k>`, whose lock the job's wrapper holds and frees at its end. A pass now ends in seconds, so a verdict returning during an update posts on the next pass.
- **Section 3f (the job bound; carry 5's bound line, built here because 3a without it would report every relay update as push-stuck at 900 s).** `stuck_arm`'s `STUCK_PY` takes `HPO_RELAY_JOB_STUCK_SECS` (default 7200) and the live jobs' recorded branch-lock names (`job_locks`); such a lock's why ends ` relay-job`. Every other lock keeps `HPO_PUSH_STUCK_SECS` 900.
- **Carry 0, section 3d.** `nobody_owed`, read by `noreturn_arm` inside the window, owes `seat-no-return ... NO BODY <topic> code <tip12> <age>min continuation` (or `pending fold`) when `handoff/` or `handoff-wip/<topic>` moved after the fire, `handoff-body/<topic>` did not, and the newest code commit is older than `HPO_RELAY_NOBODY_SECS` (default 3600, P611's measured threshold). `ledger.py`'s 4 h line stays. The RCA lands as `dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md` (first of the two groups to merge; design section 7).
- **Carry 1 and Carry 2, section 3e.** `update_pr.sh`'s holder loop takes every worktree on the branch under `$PR_STATE` (was `$P` = `$PR_STATE/pr`), keeps both guards, and adds a third outside `$P`: `worktree_gc.sh --held` (its existing `cwd_inside`: cwd, argv, open file, live pidfile; the path passed in `WORKTREE_GC_HELD` so the probe's own argv is no holder). Held (1) or unreadable (2) keeps the worktree, so the run stays BUSY as before.
- **Carry 4: dismissed** with the number in `## Figures`.

Holder paths (carry 1's precondition, from the orchestrator's re-dispatch): holder A `$HPO_STATE_DIR/s14/seat/dispatch/s14-40/wt3479` (a dispatch seat's per-PR worktree; tick-loop.log lines 24920 and 24950), holder B `$HPO_STATE_DIR/train/wt/<pr>` (`merge_train.py`'s `self.state / "wt" / str(pr)`, the train run with `--state-dir $HPO_STATE_DIR/train`). Both lie inside `$HPO_STATE_DIR` and outside `$P`, so the scope does not widen past the state dir. Out of scope: worktrees outside `$HPO_STATE_DIR` (the seats' own checkouts under the seats root and `.claude/worktrees`), each a live seat's cwd or a hand-run checkout `worktree_gc.sh` owns, not an instrument holder; carry 1 names none there.

After this lands the host relay's old `<state>/relay-tools` worktree is unused (slot 0 is `relay-tools-0`, the design's name): a clean detached tree for a hand `git worktree remove`.

Alternatives (design section 4, plus this build's): a second watch-mode relay (two writers of `<log>.level`, out of tree); concurrent updates the pass still waits on (the pass blocks on the slowest); probe_arm polled inside the wait (interleaves level_set); keeping 900 s and silencing relay-job locks (carry 5's bound line never prints); for the third guard, a copy of `cwd_inside` in `pr_args.sh` (two owners of one concept) or sourcing `worktree_gc.sh` (it runs its main body on source) -- `--held` keeps one owner.

`handoff_push.sh` is owed by the orchestrator at code `563598c2d8f731e2607dd4a1d63e479b39ce80d5`: this cloud seat holds no hpo-author App credentials (`app_mint.sh` reads `$HOME/.zcode/hpo-author.appid.txt` and `.pem`, both absent here), so `app_push.sh` would refuse at its mint, and the seat does not work around that refusal.

## Head

d872d9955469083ec1878b900fe2917b807c4049, the handoff head: the fixer's code head 563598c2d8f731e2607dd4a1d63e479b39ce80d5 merged with origin/main 2a16b5437b (#4063, which shares `tools/audit/seat/cloud_relay.sh` and landed first). The merge had no conflict. `bash tools/audit/seat/cloud_relay.sh --self-test` on the update seat's macOS host printed `545 checks, 79 failed` both at 563598c2d8 and at d872d99554, with the same failing rows, so the merge adds no failure. That host result differs from the fixer's run; CI's Linux runner is the authority.

## Mutation proof

`mutant_run.py --list --diff 6c36d87a3b...HEAD` draws no mutant: every changed production line is shell, which it does not draw, so each target is mutated by hand in a git-archive copy of the head and the instrument's own self-test is the killing check (driver: one python edit per mutant, then `bash tools/audit/seat/cloud_relay.sh --self-test`).

Each line: the tag, the edit, then the `cloud_relay self-test` result and the rows that went red (verbatim names, truncated to the first two where more).
- `mut:reapfirst` (`jobs_reap` replaced by `:`): `545 checks, 96 failed`, among them `once its status is written the next pass reaps it: REAPED #41 rc=0 after <s> s, then the reviewer dispatch` and `dispatch runs at the NEW head`.
- `mut:slotbound` (the slot-bound line deleted): `545 checks, 1 failed`: `a PR past the slot bound is not launched and is owed QUEUED on the level`.
- `mut:jobbound` (`(jlim if n in jobs else lim)` replaced by `lim`, the 900 s bound for every lock): `545 checks, 1 failed`: `a live relay job's lock held 20 min is not STUCK: its bound is HPO_RELAY_JOB_STUCK_SECS (mut:jobbound: 900 s reports it)`.
- `mut:nobodywin` (`[ "$age" -le "$win" ] &&` removed, the win fall-off): `545 checks, 1 failed`: `carry 0: a fire past HPO_RELAY_NORETURN_WINDOW_SECS stays silent (the win fall-off, dr-nobody-gate)`.
- `mut:nobodyage` (`-gt "$nb"` replaced by `-ge 0`): `545 checks, 2 failed`: `carry 0: code 30 min old, under the bound, is silent` and `a seat whose handoff-wip moved after its dispatch is not reported (null control: it returned)`.
- `mut:updating` (the UPDATING line deleted): `545 checks, 2 failed`: `a PR whose update runs is owed '#<pr> UPDATING pid=<p> <age>s' on the level (#3358: never skipped in silence)` and `a job whose status is partial is kept, not reaped: its PR stays UPDATING and nothing is relaunched`.
- `mut:reappartial` (the partial-status `case` replaced by `:`): `545 checks, 1 failed`: `a job whose status is partial is kept, not reaped: its PR stays UPDATING and nothing is relaunched`.
- `sync`, the null control of section 3a (the launch `( set -m; job_run ... & )` made a foreground `job_run ...`, the base's wait): `FAIL a relay pass returns with its update's whole tree alive, a job outside the relay's tree (was: a relay TERMed mid-update leaves none of it alive)`, then `cloud_relay: BOUND: the self-test passed 1200 s, so its whole session is ended` (each pass now waits on a blocking stub), so the run ends red before the P12 stall rows; the stall rows are read against the base's wait only through that bound.
Each mutant ran on a git-archive copy of `9da1b3081c`; the unmutated tree there: `cloud_relay self-test: 545 checks, 0 failed` (rc 0, 3m36s).

`update_pr.sh` (killed inside `pr_args.sh --self-test`, which runs each mutant against a copy):
- `mut:holderscope` (the loop's `$PR_STATE/` reverted to the base's `$P/`, the fix's own revert): `ok     mutant mut:holderscope (the loop reverted to $P/ alone, the base): the seat's worktree holds the run BUSY (75)`.
- `mut:holderlive` (the third guard deleted): `ok     mutant mut:holderlive (its line deleted): the worktree a live process stands in is detached under it`.

Not built here, so no tag (part 2's carries): the conflict key's main sha (3c, carry 5), the disposed skip (carry 6d).

## Null control

- Section 3a reverted alone (`sync` above: the launch made synchronous, the base's wait): the first rewritten row goes red and the self-test runs past its 1200 s bound; the unmutated tree passes every row in 3m36s.
- Holder loop: a live cwd inside the seat worktree, a commit origin lacks, and an unreadable `lsof` each keep it BUSY (75), on the branch (three `null control` rows in `pr_args.sh --self-test`).
- Job bound: a hand run's lock at 20 min is STUCK at 900 s; a hand run whose lock name shares the job's prefix (`fix-job-2` beside `fix-job`) keeps 900 s (dr-stuck-name).
- NO BODY: a body 30 min old after the fire is silent; code 30 min old is silent; a fire past the window is silent.
- Slots: `HPO_RELAY_UPDATE_SLOTS=2` launches the PR the default bound queues.

## Figures

Measured at head `563598c2d8f731e2607dd4a1d63e479b39ce80d5` unless a line names `9da1b3081c` (whose tree differs from the head only in `job_tail`'s two here-strings and one awk read in `cloud_relay.sh`, the R2 anchor in `r10_ledger_mutants.py` and one comment line in `pr_args.sh`'s self-test; `update_pr.sh` and `worktree_gc.sh` are unchanged since it), base `6c36d87a3b`; origin/main at `6c57eb2ee6`, `date -u` 2026-12-04T03:16:32Z.
- `bash tools/audit/seat/cloud_relay.sh --self-test` at the head, a clean tree (`git status --short` empty after): `cloud_relay self-test: 545 checks, 0 failed`, rc 0, 3m18s. Rule: every `chk` row, each FAIL counted.
- `python3 tools/audit/seat/r10_ledger_mutants.py --self-test` (every plant's anchor occurs exactly once): `r10_ledger_mutants self-test: 194 checks, 0 failed`; `python3 tools/audit/seat/r10_ledger_mutants.py R2_reviewer_not_owed`, the plant re-anchored on `job_tail`'s line: `RESULT mutant=R2_reviewer_not_owed rc=1 fails=1`, `FAIL reviewer-fire is opened in the ledger with pr, head and nonce`. This repairs prepr's predicted `governance / instrument-self-tests` red (`R2_reviewer_not_owed: anchor occurs once in tools/audit/seat/cloud_relay.sh`), the anchor having moved from handoff_arm's 6-space indent to job_tail's 4.
- `bash tools/audit/seat/pr_args.sh --self-test` at `9da1b3081c` (update_pr.sh's self-test delegates to it): `pr_args self-test: 298 checks, 0 failed`, rc 0.
- `bash tools/audit/worktree_gc.sh --self-test` at `9da1b3081c` (its `cwd_inside` moved above the self-test block for `--held`): `worktree_gc self-test: 160 checks, 0 failed`, rc 0.
- `WORKTREE_GC_HELD=<dir> bash tools/audit/worktree_gc.sh --held`, a `sleep` standing in the dir: prints `cwd-inside`, rc 1; null control, an empty dir with no process: rc 0.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, every metric at or under its budget, none moved by this tools-only diff.
- `python3 tests/closure.py select --diff 6c36d87a3b --workdir <d>`: `MODE: SCOPED -- 1 script(s) run, 37 scoped out`; `scope.run` names `tests/doc_claims.py`, run with `PYTHONPATH=tests/hastub`: `ALL 449 checks PASSED`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff-wip/r11-carry-relay-p12 --commits HEAD --over 6c36d87a3b`: no output, rc 0 (the RCA file included).
- Holder-loop seams, rule `git grep -n 'grep "^\$P/"\|grep "^\$PR_STATE/"' -- tools/audit/seat`: `update_pr.sh:70` (the widened loop, closed here), `pr_args.sh:1121` (this diff's mutant row) and `pr_args.sh:2054` (a comment, corrected here to name the widened scan). The design's census at the base named `update_pr.sh` alone.
- Stuck-bound readers, rule `git grep -n HPO_PUSH_STUCK_SECS -- tools`: `cloud_relay.sh` (the header comment, `stuck_arm`, its refusal line) and `instruments/cloud_relay.sh.md:70`; each now reads or names the job bound beside it. Nothing else reads the bound.
- Relay update launches, rule `git grep -n 'update_pr.sh"' -- tools/audit/seat/*.sh tools/pr/*.sh` less `pr_args.sh`: `cloud_relay.sh:810` is the one production launch (the rest are its self-test fixtures); `open_pr.sh` and `handoff_push.sh` are hand-run (design section 5).
- Carry 4, `bash tools/audit/seat/tick_loop.sh --self-test` once, in a worktree detached at the base `6c36d87a3b` (behind origin/main `6c57eb2ee6`): `tick_loop self-test: 48 checks, 0 failed`, rc 0; `git rev-parse HEAD` `6c36d87a3b...` before and after and `git symbolic-ref -q HEAD` failing (still detached): HEAD moved in 0 of 1 runs. Its rows pass in the same run, the null control that fails when HEAD moves: `ok   the self-test run from a detached checkout behind origin/main passes and does not move its HEAD` (tick_loop.sh:505) and `ok   the self-test run with GIT_DIR naming a detached checkout behind origin/main passes and does not move its HEAD` (:507). `git diff --stat e648b60aae HEAD -- tools/audit/seat/tick_loop.sh`: empty. Carry 4 is dismissed: not reproduced (0 of 1 detached runs moved HEAD; 0 of 1 at 60bf20fb40 by the previous seat).
- Carried figures with no in-tree enumerator (P611's 124 of 628 fires, the stall durations, the result's 96 a week) are cited in the RCA file from the ruling that measured each, not re-measured here.
- Job-bound enumerator (design section 3f): `grep -o 'REAPED #[0-9]* rc=[0-9]* after [0-9]* s' <relay log> | awk '{print $4}' | sort -n`: n 0 at this head (no relay has run a job), so no p90 or max.

## Red checks

none

## Forward-carry

- Carry 6b's fixer-queue routing of a HELD-STALE blocked verdict stays owed, as the design keeps it (design sections 2 and 7): not built in part 1; it stands in this group's brief as carry 6 in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`, which part 2 builds from. Carry: dismissed: already this group's carry 6 on the round roster, which part 2 builds from; a second copy would duplicate it
- Carries 5, 6 and 7 (the conflict exit 3c, the disposed skip, the HELD-STALE why, the check-script prototype) are part 2 of this group, dispatched at this handoff; their text is this group's carries 5-7 in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster`. Carry: dismissed: already this group's carries 5-7 on the round roster, which part 2 builds from; a second copy would duplicate them
- dr-bound-censor (verdict e39757f7a7, answered in `tools/audit/seat/cloud_relay.sh` `jobs_reap` and its instruments page `tools/audit/seat/instruments/cloud_relay.sh.md`): every ended job prints `REAPED`, a wrapper killed by hand included (reaped rc 1, `update ended without status`), so the enumerator `grep -o 'REAPED #[0-9]* rc=[0-9]* after [0-9]* s' <relay log> | awk '{print $4}' | sort -n` is uncensored. No relay has run a job at this head, so n is 0 and there is no p90 or max yet; the orchestrator re-sets `HPO_RELAY_JOB_STUCK_SECS` when that max exceeds 7200 (design section 3f). Carry: dismissed: answered by the REAPED line every ended job prints, pinned by the row "a job whose wrapper is gone with no status is reaped rc 1 (REAPED)"
- dr-stuck-name (answered in `tools/audit/seat/cloud_relay.sh` `STUCK_PY`): `STUCK_PY` matches the exact names the job directories recorded (`job_locks` reads `fields` line 8), never a name rebuilt from a branch; row "a hand run whose lock name shares the live job's prefix (fix-job-2) keeps 900 s" pins it. Carry: dismissed: built and pinned in this diff

## Friction

none
