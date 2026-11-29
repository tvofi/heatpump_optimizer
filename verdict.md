Fix review: merge a86080e7785676189e03157ae217e4e1317a9c64

bus-nonce: 69746362a1fbc2197ee6d3c3c682e22e

Round 1 (first review of #3944; packet: full scope, no --reviewed-head).

## Findings

- Surviving mutant, measurement-only line: `prelude.timing`'s `"local_s": r(max(0.0, wall_s - meter.api_s - meter.sleep_s))` with `- meter.sleep_s` dropped passes both self-tests, because the one prelude-level timing fixture has `sleep_s` 0.0; no check pins that a backoff is excluded from `local_s`. The line decides nothing (exit codes and stdout unchanged), so it is not a block; a later #3885 stage that reads `PRELUDE-TIMING` to size a deferral must not trust `local_s` under a nonzero `sleep_s` until a prelude fixture with a 5xx backoff pins it (control: this mutant, which must fail). Carry: #3885
- Surviving mutant, measurement-only line: `Meter.slept`'s `path.split("?")[0]` replaced by `path` passes both self-tests (the fixture path holds no `?`), so the query-strip of a nap's path is unpinned. Decides nothing. Carry: #3885

## Notes

- Note: stale-body: the body's `## Head` section calls df3dbd86 "this PR's head" beside a86080e7; the head is a86080e7 (re-read before return), and the PR's tools code equals the measured 8aace38 (0-line diff). Paperwork, not a block. Carry: dismissed: body wording only, the code it describes is verified at the head

## Evidence


- HEAD: `ev/HEAD.txt` holds a86080e7785676189e03157ae217e4e1317a9c64; commits in `ev/commits.txt`. PR code at the head equals the body's measured 8aace38: `git diff 8aace38e81fd a86080e77856 -- tools/ci/ghapi.py tools/ci/prelude.py` is 0 lines (the two later merges are main's, no resolution).
- Roles drift: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty, contract current.
- Merge with main: `git merge-tree --write-tree origin/main a86080e7` rc 0 (tree dec4241a), no conflict; base 1059c04 is origin/main's tip.
- Self-tests at head (`ev/selftests.txt`): `ghapi self-test: 36 checks, 0 failed`, `prelude self-test: 168 checks, 0 failed`, both matching the body's figures.
- Mutation proof re-run (step 1), my own driver applying each mutant alone to the head worktree and running both self-tests (`ev/mutants.txt`): every mutant the body names KILLED (drop `meter.slept`, drop `meter.api_s +=` in get, drop `self.api_s +=` in `__call__`, raw get passed to `outputs`, drop `report`'s stderr print, drop summary `fh.write`, outcome always `ok`, drop `outcome = "rate-limited"`); extra mutants KILLED: drop `self.naps.append`, drop `self.calls += 1`, `api_calls` -> 0, run attempt -> 1. Two SURVIVED (Findings above).
- Null controls (step 3): `Meter: an answer at once sleeps nothing (null control)` and `L3 null: a prelude deferring to nothing names no run` pass at head and the `meter.api_s` mutant reddens the first; `rate limit fails closed` passes.
- Finder's harness: the packet names none; #3885 asks only that the prelude separate API time from sleeping time and name the runs that delayed it. The only sleep left in `tools/ci/prelude.py` is ghapi's RETRY_5XX backoff (grep: no `time.sleep`, `wait_sources` gone since #3935), so `sleep_s`/`naps` cover the class; one-seam class, no enumeration rule owed. Prelude-importing harness `dev/audit/harnesses/r10_ci_slim/gate_satisfiable.py` prints `GATE SATISFIABLE` at head (`ev/harnesses-head.txt`).
- Callers: no module outside `tools/ci/prelude.py` calls `prelude.main`, so the `get=None` default change reaches no other caller; `ci.yml:161` sends stdout to `GITHUB_OUTPUT`, the timing line goes to stderr, so outputs are unchanged.
- Claims / versions (steps 4, 5): diff touches only `dev/programme/delivery/3944.md`, `tools/ci/ghapi.py`, `tools/ci/prelude.py`; `VERSION`, `RELEASE_NOTES.md`, `custom_components/` (manifest) and `tests/golden/` untouched, so no fixture moves and no claim is owed.
- Step 14: no budget, closure, ledger or golden file moves; structure ratchet measures `custom_components/` only, untouched.
- Figures not re-derived by me: `ALL 2794 ENTITY CHECKS PASSED` and `Architecture score: dS +0.0000 NULL` (both taken at 59c100b6 per the body); cited to CI's `arch-score` and the gate lanes instead.
- Owed reds: `ev/owed-reds.txt`. CI classify: `ev/classify-log.txt`, its last line quoted in the Red checks bullet.
- Live CI cannot show the new line on this PR: the prelude job (141186265986) prints `programs restored from 1059c04a…` (its pinned step checks out `tools/ci/*.py` at the base), so this head's `PRELUDE-TIMING` first runs on main after the merge; ghapi.py and prelude.py are restored together, so no mixed-version import arises. The self-tests above are the only execution of the new code before merge.
- Red checks: owed set in `ev/owed-reds.txt`. `gate` (141186974890, run 46211576725) read failure at 01:35 while `tests / closures` still ran; `nightly-status` red is outside the owed set. Final classify at this head: `GREEN a86080e7785676189e03157ae217e4e1317a9c64 pending: none red: none` (rc 0, 02:27:08 UTC), so no owed red stands at the head and none is answered.
- Head re-read before return: PR head still a86080e7785676189e03157ae217e4e1317a9c64.
- carry_audit over the PR body's carry sections (`ev/pr-body-carry-sections.md`, an excerpt of the live body) and this verdict: `ev/carry-audit.txt`, rc 0.
