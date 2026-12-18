Fix review: merge b676d0b7be80c512331b2743c05ed8e046a246d7

bus-nonce: 7c71dce41bd19853b1555b05d6f71b3c

Round 1 (full review; no earlier verdict). Head re-read at verdict time: refs/pull/4345/head = b676d0b7be80c512331b2743c05ed8e046a246d7, the head measured.

## Specific check: app_push.sh self-test repair (80580a75)

Verdict: the repair fixes the fixture; it does not weaken the test.
- The arm's assertions are byte-unchanged; the only change adds `git archive HEAD CLAUDE.md dev/governance` to the throwaway repo, so `frictionResolves` can resolve `good.md`'s `ratchet-budgets` id. Without the corpus every id is refused, which is a fixture artifact, not the condition the arm guards.
- `bash tools/pr/app_push.sh --self-test`: head b676d0b7 rc=0, 220 ok, 0 FAIL; main 88962284 rc=0, 220 ok, 0 FAIL; previous head 6b9081d5 rc=1, 1 FAIL `... lowers a budget cap passes ... (got 'rc=10', want 'rc=00')`. Head matches main on both the lowered-cap arm and the raise null control.
- Mutant nobase (drop `--base "$base"` from `row_only_checks`, the read the arm exists to guard): rc=1, `got 'rc=11', want 'rc=00'` and the raise null control `got 'rc=101', want 'rc=110'`. KILLED, as on main.
- Mutant nocorpus (revert the repair): rc=1, same FAIL as 6b9081d5. KILLED (matches the body's claim).
- Mutant noread (policy_lint.mjs's `was not read` refusal -> `if (false) return ''`): the app_push self-test still passes, at head as at main. The arm passes `--base`, so it never reaches that refusal, and this PR does not change that. The mutant is KILLED by policy_lint's default acceptance: rc=1, `FIXTURE VACUOUS: the raise-justification arm on a budget path, no --base ... must draw exactly one, naming 'was not read'`.

## Evidence

- Merge: `git merge-tree --write-tree origin/main b676d0b7` exit 0 (tree 483adf5f), clean.
- CI: per owner remedy 2026-12-16, cloud CI ref ciproxy/4345-b676d0b7 RESULT.md reads `VERDICT: PASS` at head b676d0b7, main 88962284 (ev/ciproxy-RESULT.md). The live GitHub `merge_train.py classify` prints `RED b676d0b7... pending: none red: gate` (ev/classify.txt). The `gate` job log names only `FAIL governance / policy-docs: failure (this run)`. Policy-docs fails only on `machinery_ratchet.py --check-event`, `FAIL target nonproduction_merges 412 <= 406 + band 5`, a window count over merges that reads no line of this diff. `tests / nightly-status` is red too but is not in the owed set.
- PR mutants, re-run by hand with `node tools/policy/policy_lint.mjs --pr-body <body> --head 0*40` on bodies built from good.md (nofile / none-with-text / ok / none-then-entry / none). Head 1/1/0/1/0; main 0/0/0/0/0. M1 (`frictionResolves` -> `return true`): nofile rc=0, and the default run rc=1 with `FIXTURE VACUOUS ... "id \`budgets\` names no policy file"`: KILLED. M2 (whole-section `isFrictionNone`->`isNone`): none-with-text rc=0. M3 (line-level): none-then-entry rc=0. Both change exactly the rc values that tests/entities.py's new check asserts (`none_with_text` rc==1, `none_with_text_then_entry` rc==1), so the kill follows from that code. I did not observe it here: tests/entities.py does not import in this container (`No module named 'homeassistant'`). The ciproxy scoped run includes entities at rc=0 at the head.
- Null control: the `file_id` / ok body is accepted at head and main (rc=0), and a bare `none` is accepted at both.
- vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- VERSION, manifest, RELEASE_NOTES.md and tests/golden are untouched (three-dot diff empty). No custom_components/ or www/ in the diff, so there is no D12 matrix to check.
- Figures I could not re-derive here: the census figures (`count_agrees_head=569`, `no_file=105` of 174) and `TOTAL: 0 error(s) across 58 policy file(s)` at the pristine head. The mutant default runs printed `TOTAL: 0 error(s) across 58 policy file(s)`, which agrees with the file count.

## Notes

- Note: root-cause-unanswered: the owed red `gate` is not named in `## Red checks`; its only cause is `governance / policy-docs`, which the body does answer. Carry: dismissed: paperwork note under C5; the body answers the underlying red
