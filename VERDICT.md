Fix review: merge de5d7953d39b987e56ca68c81b305eef49aed21a

bus-nonce: 173261adb4e1eb33d3f6ed492c14b906
pending-ci: gate

## Scope

Round 1 (first review, full scope: no `--reviewed-head`). PR #3971, head `de5d7953d39b987e56ca68c81b305eef49aed21a`, merge base `456613c0cfa0b800cc1f82488e13e28901cadc49` (= origin/main at review time). The diff touches `.github/workflows/codeql.yml` (python matrix timeout 120 -> 180 and its header comment), `tests/entities.py` (`_PY_WORST_CASE_MIN` 76 -> 121, comment and message) and `dev/programme/delivery/3971.md`. Nothing under `custom_components/`.

Note: figure: the header comment in `codeql.yml` and the failure message in `tests/entities.py` both say "11 jobs capped at 120.1 minutes" over main's 40 newest ci.yml push runs, with the window starting 2026-11-27T05:28Z. Re-derived with the workflow comment's own enumerator, the 40 newest runs span 2026-11-27T05:04:44Z to 2026-11-29T14:35:24Z. Their attempt-1 python jobs are 15 CAPPED (120.1 to 120.2 min), 3 UNCENSORED (103.3, 110.6 and 117.3 min), 8 SKIP (light push), 13 cancelled early and 1 failure (92.0 min). So the capped count is understated (15, not 11) and the window start differs. The conclusion still holds: the worst case is censored above 120, so the floor of 121 is unchanged.
Note: figure: the 44.4 min extraction / 74.7 min evaluation / query 6 of 52 split and the 107 to 153 min projection come from job logs that I did not read. Only the job totals were re-derived: 456613c0cf's job 141380292213 was cancelled at 120.2 min, and b0a4ae22de's job 141087910754 succeeded at 117.3 min with an analysis step of about 116.8 min.

## Evidence

- RESULT mutation-proof: on head with the python leg reverted to `timeout: 120`, `tests/entities.py` reports `1 of 2821 ENTITY CHECKS FAILED`. The failing check is "codeql.yml's analyze cap is per leg: python clears the measured worst case, the others stay at 45" (`ev/entities-mut-python120.txt`).
- RESULT null-control: on head with the actions leg raised to `timeout: 180`, the same single check fails, `1 of 2821` (`ev/entities-null-actions180.txt`). The body's null-control claim reproduces with the real check, not only with the fixer's standalone replica.
- RESULT head: the unmutated head reports `ALL 2821 ENTITY CHECKS PASSED` (`ev/entities-head-unmutated.txt`). The boundary mutant, python at `timeout: 121`, also passes (`ev/entities-boundary-python121.txt`): the floor sits at the first whole minute past the old cap, as the body states.
- RESULT finder's harness: none is named. This is a CI-cap hotfix with no finding harness. The body says the behavioural proof is the first main push run that finishes `Analyze (python)` under the cap, and the PR's own pull_request leg ignores `tests/` and `dev/` and cannot show it. That is consistent with `codeql.yml`'s path filters.
- RESULT census: `ev/codeql_py_census.tsv` has one row per job (47 rows: 40 runs, 7 of them re-run), read through the GitHub Actions API by a subagent of this seat with the enumerator from the workflow comment. I recomputed the class counts from the TSV.
- RESULT merge: `git merge-tree --write-tree origin/main de5d7953d3` exits 0 with tree 8c95855065 (`ev/merge-tree.txt`).
- RESULT versions/claims: the three-dot diff touches none of `VERSION`, the manifest, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` or `card_claimed_drift.txt`. No solver, fixture or golden path is reachable, so `env_drift.py --all` was not owed.
- RESULT class: this is a one-seam class, the python leg's per-leg cap, and the body names no enumeration rule. The other two legs are pinned at 45 by the same check (the null control). The gate job's own `timeout-minutes: 15` only starts once its needs have finished, so it does not cap the codeql leg.
- RESULT metric (step 14): `_PY_WORST_CASE_MIN` 76 -> 121 is earned. It equals the new censored bound + 1 from the census, and removing the mechanism (cap back to 120) turns the check red. No budget, closure, INERT entry, ledger or archscore figure moves.
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT carry: the body's forward-carry is `dismissed: queued as round-end proposal P-R11-CODEQL-PY-TIMEOUT-RCA`, and the packet's `carry_audit` reports 1 routed, 0 unrouted.
- RESULT red checks: the body's `## Red checks` answers `gate` (main red). It names no cheaper detector, because only a full push run on main extracts the whole python path set. That is an answer to the trigger, so no `root-cause-unanswered`.
- RESULT CI: classify at 17:40:20Z printed `WAIT de5d7953d39b987e56ca68c81b305eef49aed21a pending: gate red: none` (rc=3) after ~30 min of polling from 17:10Z; full log `ev/classify.log`. Head re-read at 17:40Z: unchanged.
