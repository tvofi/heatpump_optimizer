Fix review: merge a4b7070cf88959f4ad6b884f391c493f77654e10

bus-nonce: f4b7f9af49da10f10fbdd4a4ccb59aef

Round: 2 (delta over the reviewed head 8b76c243e97affc01ae95c95bc593ba0ea444e18).

## Findings

- Note: root-cause-detectable: governance / wave-script. It went red at 8b76c243 and is in the owed-reds set. The body names it only inside the `pr-contract / pr-contract` line and does not answer the trigger. The cheaper detector is `node tools/policy/check-wave-script.mjs`, which runs locally in about a minute before the handoff. This is a paperwork note, not a block (C5). Carry: dismissed: paperwork note, resolved at merge under card C5

## Evidence

- Scope is the delta (fix-review.md step 12). `git diff 8b76c243 a4b7070cf88959f4ad6b884f391c493f77654e10` touches only `.claude/workflows/audit-find.js` and `dev/audit/config/finding.schema.json`, adding one id, R11-SELFTEST-LIVE-CAP-RACE, to the class_guess enum (ev/delta-stat.txt). The delta has no `custom_components/` lines, so nothing widens the scope.
- The previous block is resolved. At the head, `node tools/policy/check-wave-script.mjs` prints `302 passed, 0 failed` (ev/wave-script-head.txt).
- Mutant: I removed the new id from both enums at the head. The check then printed `301 passed, 1 failed`, the failure being `class_guess is exactly the tools/audit/bugclasses.json ids plus "new"`. Restoring the id restores the pass, so the check kills the mutant.
- The generated block is reproducible. `python3 tools/audit/fold_ledger.py sync` at the head prints `already carries` and leaves the tree clean.
- I re-ran the earlier round's mutation subject at the head. `check_scopes.py --self-test --repo .` prints `SELF-TEST passed` with rc 0.
- `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- `git merge-tree --write-tree origin/main a4b7070cf88959f4ad6b884f391c493f77654e10` exits 0, so it has no conflict with main.
- My role contract is current. The main-side diff in `dev/governance/roles/` was already in the rendered role pack. No `custom_components/` or `www/` diff, so D12 does not apply. VERSION, the manifest and the notes heading are untouched.
- CI: `merge_train.py classify a4b7070cf88959f4ad6b884f391c493f77654e10 --pr 4212` prints `GREEN a4b7070cf88959f4ad6b884f391c493f77654e10 pending: none red: none` (ev/classify.txt). `tests / nightly-status` is red and is not in the owed set.
- The PR's live head over REST is a4b7070cf88959f4ad6b884f391c493f77654e10. `seat_comms.sh` init printed `resumed 5feb5e3b4353`.
