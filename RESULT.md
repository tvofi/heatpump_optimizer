Ready: fc7377ddbd1ddfdd77b3ed3e5530d6f65240db50

# open-ready-gate-1a

Head on refs/heads/handoff-wip/r13-gate-1a-open: reviewed head ea4b22cacc8d0753eacb332784c039e527048500 plus one merge of main d04c3bef186f3f4df0bc8d4eead12773a32b869c. No pull request and no comment.

## Differs from the reviewed head beyond main's own files

Nothing. No merge conflict. The added and removed lines of `git diff <merge-base> ea4b22c` and of `git diff origin/main fc7377d` are identical. The two files both sides touched, `.github/workflows/governance.yml` (main: timeouts and their comment; branch: the removed self-test step) and `tests/closures.json` (ledger merge driver), were read back and hold both sides' clauses. No new merge call or use of the removed items appears in main's added lines under tools, .github, .claude and dev/governance.

## Checks

Gate: MODE: FULL (tools/ci/selftest_closures.json), ALL TEST SCRIPTS PASSED. typing_ruler skipped mutants (HPO_TYPING_PYTHON unset). policy_lint --budgets, structure.py, brief_lint, the self-tests listed in BODY.md and prepr.sh scoped: green (code and closure steps skipped by ruling). Red history not read in this box.
bus.sh --self-test failed once on `null control: a dead holder's lock is taken over and released (P354)` while first run at this head, passed on the re-run; green at main. Not seen red at main.

## Needs attention

The verdict carries notes to R13-GATE-writer-reviewer and R13-GATE-one-door. Neither is a group of any roster, so pr-contract's carry arm refuses them as destinations. BODY.md writes them `Carry: dismissed:` with that reason. The notes are not fixed: whoever adds those groups has to take them over.
dev/audit/harnesses/r12_4596_admin_merge_verdict.py loads the removed program (named in BODY.md).
