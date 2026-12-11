Fix review: merge b0eb2ecaa6905e25008c2b849ab5a9005445b3f4

bus-nonce: 85c70b6f19128628229de358f9f06657
pending-ci: gate

## Evidence

- This is round 2 at an unchanged head: a CI-only re-verdict after 78b4c6e1, per the dispatch note. That verdict blocked b0eb2eca only on stale gate deferrals. No code delta since, so the code was not re-reviewed (fix-review.md step 12). Role contract checked against main: empty diff at faedc1c7.
- Merge with main: `git merge-tree --write-tree origin/main b0eb2eca` exits 0. The LEDGER-MERGE driver resolved tests/closures.json as a set (ev/merge-tree.txt).
- Diff scope at the three-dot merge base 12c3eaaa (ev/diffstat.txt): .github/workflows/governance.yml, dev/audit/harnesses/r11_selftest_timeout.py, dev/programme/delivery/4203.md, tests/closures.json (+1 inert_reads entry), tools/ci/selftest_scope.py, tools/ci/selftest_scope_mutants.sh. Nothing under custom_components/, www/, tests/golden/ or either claim file. VERSION, manifest and notes are untouched. D12 matrix not reached.
- Gate checks at the head (ev/check-runs.json):
  - code run 48498674588 attempt 3: gate success at 23:04:20Z (suite 131105309470).
  - edit run 48621949503: gate success at 19:15:29Z (suite 131443405848).
  - edit run 48498678454, suite 131105319309: gate failure at 09:12. Its log says only "FAIL run(s) [48498674588] at this head are still being judged; their gate decides" (ev/gate-149009990650-deferral.txt). That is a deferral to the code run, whose gate has since concluded success.
  - Every other required (owed-reds) context is success. The only red at the head is tests / nightly-status, which is outside owed-reds, so it is neither answered nor a block.
- `merge_train.py classify` polled from 23:46 to 00:13Z: WAIT `pending: gate red: none`, with one RED `red: gate` read at 00:11:44 (ev/classify-polls.txt). latest_runs keeps the worst gate suite. Suite 131105319309's deferral failure is deferred while a repo-wide gate-sweep run is queued, and reads final-red between sweeps. The deferral it waited on is resolved, but no sweep re-ran its gate in the window. Hence `pending-ci: gate`: the relay posts this verdict only once classify reads the gate green at b0eb2eca, and refuses it over the red. Re-running run 48498678454's failed gate job, as the orchestrator or sweep would, is what clears it.
- The ciproxy/4203-b0eb2eca-r2 failures are read as unrelated:
  - stress.py's 1.050x against a 1.05x allowance comes from a CPU-starved box. The diff changes no production or solver code, so no timing it reaches moves.
  - env_drift/card_drift compared main's 35 newer www/golden commits against the stale merge base 12c3eaaa. The diff touches no golden, no claim file and no card or www code, so no fixture moved by this PR. GitHub CI's own required checks are green.
- Not re-run, per the brief (no code re-review) and the cite-CI rule: the gate, the mutation table, and env_drift --all locally.
