VERDICT: PASS

head=55f9bb03525cbe7f557fd9bc4e2f52d610fa6bd1
target=ciproxy/batch-tools-55f9bb03-mutants
command: node tools/policy/policy_lint_mutants.mjs   (CI step policy-lint-mutants in .github/workflows/governance.yml; PYTHONPATH=tests/hastub; .claude/workflows copy absent so tools/policy path used)
rc=0
seconds: not timed on this box (run detached, completed between two wait_for polls)
FAIL lines: none
surviving mutants: none
count: 33 PIN (12 corpus, 21 record) + 1 DRIVEN entry; closing line "MUTANTS ok: every check this clone could drive turns the acceptance red when it is emptied"
lines in full log: 37 (mutants.log beside this file; host paths replaced)
note: PIN lines carry the refusal the acceptance printed when the check was emptied (FIXTURE VACUOUS / note text); they are the kills, not failures.
last line: VERDICT: PASS
