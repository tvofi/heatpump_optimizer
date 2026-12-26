head=f0fca11d46be6658cabd43f0c2dffb939a735ff1
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
tree=d24db89d7b23e06455be3ab02109aa81abcf2ae2
VERDICT: INCOMPLETE (stopped at merge check)

Planned commands, none run:
- python3 tests/closure.py check: NOT RUN
- python3 tests/closure.py no-copies: NOT RUN
- tests/entities.py: NOT RUN
- tests/guard_pins.py: NOT RUN
- policy_lint: NOT RUN
- every run step of the wave-script job of governance.yml: NOT RUN
- instrument self-tests selected by tools/ci/selftest_scope.py for the #4899 diff: NOT RUN
- python3 -I tools/audit/fold_ledger.py check: NOT RUN

Reason: `git merge --no-edit 4230235a` reported "Already up to date". Main 4230235a is already an ancestor of head f0fca11d, so the merge created no commit and the merged tree is f0fca11d's own tree, d24db89d7b23e06455be3ab02109aa81abcf2ae2. The brief requires the merged tree to start 0a595576. It does not, so the run stopped as the brief directs.
