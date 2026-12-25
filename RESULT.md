VERDICT: PASS
head=99585f95dd47b3f65b821d0522ac9534636bcf15
target=refs/heads/ciproxy/batch-tools-99585f95-scope (job 1 of 3: scope record)
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee

Planned commands (job 1):
- python3 -I tools/ci/selftest_scope.py precheck --base 88b4b39842505cf7c2b084d1c38ee3a5de9623ee   rc=1 seconds=~1300 (refusal: 10 steps traced, missing reads named; see refusals.txt)
- python3 tools/ci/selftest_scope.py record --step <the 10 steps named by precheck>                 rc=0 seconds=~2600 (recorded 10 steps; 0 failed, 0 broken traces)

Run as PYTHONPATH=tests/hastub; precheck was refused, record was the step that resolved it.
Published files: selftest_closures.json (the whole new tools/ci/selftest_closures.json), refusals.txt (the refusal lines of precheck), precheck.log and record.log (host paths replaced).
Tree: record rewrote tools/ci/selftest_closures.json in the working tree; nothing was committed to the tree.

Refusal lines (from precheck): see refusals.txt. The merge base draws most of them; main has to absorb them.
