Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Design review: R12-SEAM-cycle-lifecycle (critical path)

You are the design reviewer. Read `CLAUDE.md`, `dev/governance/roles/design-review.md`, `dev/governance/roles/designer.md` and `dev/governance/rules/`
and follow them. Repository tvofi/heatpump_optimizer. Call the owner tvofi.

The note: branch design/r12-seam-cycle-lifecycle at 7673328bd216ed786e56f41aca54fef47a6314e9 (`git fetch --unshallow origin; git fetch origin design/r12-seam-cycle-lifecycle`).
The designer's brief is below, so you can judge the note against what was asked.

Verdict: commit VERDICT.md (first line exactly `Design review: approve 7673328bd216ed786e56f41aca54fef47a6314e9` or `Design review: revise 7673328bd216ed786e56f41aca54fef47a6314e9`, then every finding with its evidence) as an
orphan commit and push it to refs/heads/design-verdict/R12-SEAM-cycle-lifecycle (-r2 if it exists).

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `design-r12-seam-cycle-lifecycle`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.


GitHub's API quota is shared by every seat: read through git, make at most a few dozen API calls in all, never loop over runs, checks or pull requests.

---

# Designer: R12-SEAM-cycle-lifecycle (critical path, the round's critical finding)

Your contract is `dev/governance/roles/designer.md` at origin/main; read it in full first, then `design-review.md`, which will judge the note.
`git fetch --unshallow --tags origin; git fetch origin plan/r12 design-input/r12-seam-cycle-lifecycle handoff/audit-r12-find-d14-s1 handoff/audit-r12-find-d14-s3`.

The group's brief and architect note: `R12-SEAM-cycle-lifecycle` in `dev/audit/rounds/round12/plan/r11/wave-r12-groups.json` at the tip of
`plan/r12`; the ordering contract is ADR-R12-038 (and ADR-R12-045) in `dev/audit/rounds/round12/plan/ADRS.md` there. The brief says that twelve
finding texts are not readable on origin: that is out of date. They are in `FINDINGS.md` at 8b5cf8ff2e7fe881f1d8d140c2c7cd184d6e7286 (`design-input/r12-seam-cycle-lifecycle`);
the four D14 texts are at `handoff/audit-r12-find-d14-s1` 29e929663c and `handoff/audit-r12-find-d14-s3` c7f13c7dc5. The round-11 files under
the same ids are other findings. No harness is published for the twelve: write a reproduction per finding from its metric and perturbation, run it at
origin/main (11aa1bc382 or newer), and give the reading with and without the perturbation. One that does not reproduce is closed with its number.

Base: origin/main. Open pull requests that touch these files: #4808, #4854, #4843, #4855, #4872, #4809, #4845 and others; read the diffs that
meet your seams and say in the note what you rely on in each, and in which order the group merges after them.

The note decides, with a measurement behind each decision:
1. The one task registry per entry: where it lives, its interface, what a spawn made after release does, and how the four modules of D1-s1-71
   (`early_cutoff.py`, `boost.py`, `fault_log.py`, `pump_arbiter.py`) and the two offer-search paths of D1-s1-05 use it. Three of those four
   files are not in the group's file list: say what the list becomes.
2. The unload order: refuse new work, cancel, await with a bound, flush the stores, release this entry's process-global keys only. What happens to
   a task that does not end inside the bound, and to the heat pump if an off period is cut in the middle: it must never stay off with nothing
   recorded to restore it.
3. Loads and restores against the store's in-flight barrier (D1-s1-03, D14-s3-03, D14-s1-02).
4. The solver process while Home Assistant stops, a send with a deadline, and the steady what-if's error handling (D1-s3-04, D1-s3-71, D1-s3-76).
5. Bounds for what is kept per process (D9-s2-02, D9-s2-03) and per entry with two or more entries loaded (D1-s1-73).
6. The cut into fixer parts, if one pull request would be too large to review: each part mergeable alone, the critical finding first.
7. The D12 matrix rows the change touches, and the null control: one entry, no unload during work, behaves exactly as before.

The enumerator of N-untracked-task is built next door by R12-INSTR-UNTRACKED-TASK; your design makes its count fall and does not write it.
No budget raise: `coordinator.py` and the structure ratchet have no room, so say what moves out or gets shorter, and check it with
`tools/audit/archscore/`. No new option.

Return: the note as one file on `refs/heads/design/r12-seam-cycle-lifecycle`, at most two pages, `node tools/policy/brief_lint.mjs` clean over its
paths, its commit message naming the head SHAs you read. If a stop in the contract applies, push the note with the stop as its first line.
Push nothing else, open no pull request. No host paths, no opinion on persons. Time box: 1 h 15 min; push a checkpoint after 40 min.



End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-review-cycle-lifecycle`