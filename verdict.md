Fix review: merge 51fe0e43d756681e72c25a2b3e51e9b0e2ff7840

bus-nonce: 83bddde8c03b71ee4496aade77ac7257
pending-ci: prelude, cancel-superseded (only contexts visible at this head; classify printed WAIT pending: gate red: none for 30+ minutes)

## Round

First round (no reviewed head). The diff touches only `tools/audit/seat/owner_only.py`, its instrument page and the delivery row; nothing under `custom_components/` or `www/`, so the D12 matrix (owner order) is not reached.

## Notes

- Note: security-control: this PR exempts `CLAUDE_CODE_MESSAGING_TOKEN` from the DX0 owner-only probe on an owner order (tvofi 2026-12-12) that this seat cannot verify from the tree; the body states it merges only on tvofi's own approving review, and the residual (local session messaging) is disclosed in the docstring and instrument page. This verdict reviews the code and its tests, not that acceptance. Carry: dismissed: owner-gated by the body's own merge condition; the owner's review decides the acceptance

## Evidence

- RESULT self-test at head: `python3 -I tools/audit/seat/owner_only.py --self-test` printed `owner_only self-test: ok (with mutants)` (ev/selftest_head.txt), which includes the four new MUTANTS entries and the updated `credential class` needle.
- RESULT mutation proof (step 1): with ` and name != MESSAGING_TOKEN and ` removed (the exemption deleted) the self-test exits 1 with `FAIL probe null: the CLI's local messaging token, by its full name, is refused nothing ...` (ev/mut_exempt_dropped.txt). This also stands as the null control: the pinned test fails with the fix reverted.
- RESULT widening mutants on line 242 only, under `--self-test --no-mutants`: case-insensitive equality (`name.upper() != MESSAGING_TOKEN`), substring (`MESSAGING_TOKEN not in name`), suffix (`not name.endswith("MESSAGING_TOKEN")`): each rc=1 with a FAIL line (ev/mut_caseins.txt, ev/mut_substr.txt, ev/mut_suffix.txt).
- RESULT one targeted mutant survived and is equivalent: putting the exemption also on the `TOKEN_VAR` arm (ev/mut_tokenvar_exempt.txt). `TOKEN_VAR` (`(?:GH|GITHUB)_...TOKEN|GH_ENTERPRISE_TOKEN|GITHUB_PAT|HPO_PUSH_URL`) does not fullmatch `CLAUDE_CODE_MESSAGING_TOKEN` (checked: False), so no input tells the two apart. This agrees with the body's claim that the `TOKEN_VAR` arm never matched the name.
- RESULT mutant count re-derived: `mutant_run.py --diff <merge-base>...HEAD --list` prints 16 mutants (ev/mutant_list.txt), matching the body. My full driver run of those 16 died before it reported anything (ev/mutant_run.txt holds only its header), so the body's "none SURVIVED" is not independently re-derived (step 8). The production-line mutants (242 LINE_REVERT/GUARD_OFF) are covered by the targeted runs above.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT the exemption is exact-name equality and case-sensitive. The near-miss set (case, plural, extra or leading segment, `-`/`.` delimiters, a dropped or inserted segment, GH_TOKEN, FOO_TOKEN) is asserted refused alone and beside the exempt name. `CLAUDE_CODE_MESSAGING_TOKENX` was not refused at the base either (the run-on rule), and that is pinned unchanged.
- RESULT step 4/5: `git diff <merge-base>...HEAD --stat -- tests/golden VERSION RELEASE_NOTES.md custom_components www` is empty (ev/untouched.txt). Claim files and versions are untouched, and there is no production change to drift. `env_drift.py --all` hit my 200 s bound on a baseline-cache miss and did not finish (ev/env_drift.txt).
- RESULT step 13: `git merge-tree --write-tree origin/main HEAD` rc=0 (ev/merge_tree.txt): merges cleanly.
- RESULT step 14: no budget, closure, INERT, ledger or golden file moves; there is no metric to earn.
- RESULT step 2/9: no finder's harness is named. The finding is the probe refusing CLI sessions, and the self-test case the PR adds drives that state, so the harness lands in the tree.
- RESULT step 11: no red at this head. The check-runs API shows prelude and cancel-superseded queued and 1 completed success. Owed-reds set in ev/owed_reds.txt.
- RESULT step 7/12: PR head as read by the REST API = 51fe0e43d756681e72c25a2b3e51e9b0e2ff7840 = measured head (ev/HEAD.txt).
