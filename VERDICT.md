Fix review: merge 289c00fd6a285543daf82182ec99775b2f8a5036

bus-nonce: 60f0d4e90823b520dfb2fb0558880b72
pending-ci: gate

Round 1 (first review; no reviewed head). Reviewed from a detached worktree at 289c00fd6a285543daf82182ec99775b2f8a5036, merge base c33242b84f18e070b31d58c3ab186a383c8d1e96.

## Evidence

- RESULT roles-current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing.
- RESULT merge: `git merge-tree --write-tree origin/main 289c00fd6a` exit 0, tree bc9acc17e7 (ev/merge_tree.txt); no conflict.
- RESULT diff scope: three paths, `tests/ci_budgets.json` (layer_violations 22 -> 2, reason, recorded_at), `tests/doc_claims.py` (a comment only), `dev/programme/delivery/4005.md`. No `custom_components/`, `VERSION`, `RELEASE_NOTES.md` or claim-file change (ev/untouched.txt); step 4 has no fixture to compare and steps 15 and 16 have no production line to judge.
- RESULT figure layer_violations at head: `vector.measure(Path('.'), None)['layer_violations']` = 2, re-derived; equals the new cap, so the lowered row is earned by the tree, not set under it.
- RESULT finder's harness at head: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D7/s1/m7_layer_edges.py` prints CARRIER setpoint_check (edges issues) and CARRIER snapshots (edges store), `RESULT layer_violations=2`, matching the body's Figures (ev/mutants.txt, "clean").
- RESULT mutation proof (step 1), the body's mutant re-run: a function-scope `from homeassistant.util import dt as dt_util` appended to `inputs.py` gives layer_violations 6 and six CARRIER lines (disinfection, price_model, quiet_windows, setpoint_check, snapshots, sysid), as the body states; `ci_ratchet.compare` prints `GREW archscore.layer_violations: 6 (budget 2)` at the head's cap and `ok ... 6 (budget 22)` at the removed one. Removing the mechanism (cap back at 22) lets the defect pass, so the movement is earned (step 14). Restored; worktree clean.
- RESULT null control (step 3): the clean tree grades `ok` at both caps 2 and 22.
- RESULT other configurations (step 6): a function-scope HA import in `sysid.py` and a module-level HA import in `price_model.py` each leave layer_violations at 2: a module importing Home Assistant itself is classified glue by the layering metric, not a carrier, and no core module imports either. The body's claim quantifies over carriers (core modules reaching HA through glue), which the inputs.py mutant exercises; these two are outside that set by the metric's definition and do not contradict the claim.
- RESULT `tests/ci_ratchet.py --self-test`: 72 checks, 0 failed (ev/ci_ratchet_selftest.txt).
- RESULT carry_audit at head (packet): 0 finding items; body Forward-carry none, Friction none, Red checks none.
- RESULT figure_lint (packet): 4 resolved, 1 not verified (the inline `python3 -c` vector.measure command); re-derived by hand above, value 2 matches.
- RESULT CI: `merge_train.py classify 289c00fd6a285543daf82182ec99775b2f8a5036 --pr 4005` polled from 05:46 to 06:16 UTC, every reading rc=3 `WAIT 289c00fd6a285543daf82182ec99775b2f8a5036 pending: gate red: none` (ev/poll.log); the review is complete, so the verdict is returned with pending-ci for the relay to post only once CI is green at this head.
- RESULT owed reds: none at this head (classify: red: none); the packet's digest `gate failure` and `nightly-status failure` were read at render, and classify decides (packet advisory required-wait).
