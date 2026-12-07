Fix review: merge d9ca51fd8d94af5459365bfadcd0fc6e1ab35be7

bus-nonce: 807694002f2595ba065e4342366dc254

Round 1 (first review of #4182; no --reviewed-head). Code verdict: merge. CI at this head: classify prints `RED d9ca51fd8d94af5459365bfadcd0fc6e1ab35be7 pending: none red: gate` (rc 1); see `## Red checks`. The red is the edit run's `gate` deferral, not this diff, so the relay will refuse to post until that gate is re-judged.

## Evidence

- Head: PR #4182 head read back by REST is d9ca51fd8d94af5459365bfadcd0fc6e1ab35be7, unchanged through the review (`ev/HEAD.txt`, `ev/pr.txt`). Roles current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Diff (three-dot against merge base e9e1124e): `dev/audit/config/scopes.json` moves `tools/audit/{archscore,round4}/**` from D5 seat s6 to s8, plus the delivery row `dev/programme/delivery/4182.md`. No `custom_components/` or `www/` path, so D12 axes are not reached and the kernel matrix does not apply.
- RESULT check_scopes head: `python3 -I tools/audit/check_scopes.py --repo .` at d9ca51fd8d94af5459365bfadcd0fc6e1ab35be7 rc=0, `ok D5 ... s6:115f/0loc/3842u ... s8:184f/0loc/3763u ... s10:437f/0loc/4331u`, `ok coverage ... unclassified=0` (`ev/check_scopes_head.txt`). Matches the body.
- RESULT check_scopes main: at origin/main 004cfc92 (main has moved past the body's 356e7dca) rc=0, `s6:268f/0loc/4286u`, `s8:31f/0loc/3344u` (`ev/check_scopes_main.txt`). The body quotes s8 3319 at 356e7dca. The new 3344 comes from main's own later commits.
- RESULT merge: `git merge-tree --write-tree origin/main d9ca51fd8d94af5459365bfadcd0fc6e1ab35be7` rc=0, so there is no conflict. check_scopes on the merged tree is rc=0, `s6 3842u, s8 3788u`, every seat under 4500 (`ev/check_scopes_merged.txt`).
- RESULT self-test: `check_scopes.py --self-test --repo .` at head prints `SELF-TEST passed (every perturbed scope refused)` rc=0 (`ev/selftest_head.txt`). `dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=0` and `OWNER-ONLY CHANNEL HELD` rc=0 (`ev/owner_only_head.txt`).
- RESULT mutants (reviewer's own, by hand on scopes.json at head, restored after):
  - M2, the glob dropped from s8 so it falls to `rest`: rc=1, `over ledger.max_units 4500: s9 holds 4579 units`. Killed. Matches the body.
  - M3, the glob also kept in s6: rc=1, 10 `owned twice` lines. Killed. Matches the body.
  - M1, the fix reverted: the body declares it survives, because main repaired the s6 cap independently with 7d28869e/#4132. That is accurate. The PR adds headroom; it does not repair the cap. The change is config only, and `vacuous_probe.py` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Claims, VERSION, manifest and notes heading: untouched, since the diff touches none of them.
- Metric earned (step 14): s6 and s8 units move because ownership moved, as `_rule` re-cut directs ("re-cut here, never sampled"). No cap moved, and the universe is unchanged at 1022.
- carry_audit at head (packet): `CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)`.
- Packet refusal: `head-ready` could not read the live head over GraphQL (HTTP 403). The head was re-read by REST instead.

## Red checks

- `gate` (owed set). Check run 146594983194 in run 47805620404 (`CI edit pr=4182`) failed at 11:25:20Z with `FAIL run(s) [47805611946] at this head are still being judged; their gate decides` (`ev/gate_edit_job.log`). That is gate.py's deferral, a red by design while the code run is unfinished. The code run 47805611946's `gate` (check run 146619267128) then concluded **success** at 12:13:11Z. classify keeps the worst of the per-suite gates (A5), so it prints RED. This diff did not cause the red, and no cheaper detector applies. It clears once run 47805620404's failed job is re-run now that the code run is done.
- `tests / nightly-status` is not in the owed set and is not answered.

## Findings

- Follow-up: the edit run 47805620404's `gate` red at this head is a stale deferral that nothing re-judged in about 3 h after its sibling code run's gate went green. classify reports RED and the relay will refuse this verdict until that failed job is re-run. Carry: dismissed: CI-run state at this head, not a defect of this diff; the orchestrator re-runs run 47805620404's failed job

## Notes

- Note: stale-figure: the body's control numbers are at origin/main 356e7dca. At 004cfc92 the merged tree gives s8 3788u, not 3763u, and stays under the cap.
