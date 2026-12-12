head=45579077438896ba72c7ded7baba79c7a5c3359e
target=45579077438896ba72c7ded7baba79c7a5c3359e
main=edae518476f1ae787407ca818df01437cad956bb
merged-tree=7dc7bcc1d96b9bdf6e37984d7f85dd48d8423b7e
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 tools/ci/selftest_scope.py select --base origin/main chose 82 steps; ran 84 incl. launch+unread (all rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds (rc 0): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs

Only failing script: tests/env_drift.py --all e6591256e96d350973bd435bed1cd99465754a54 (rc 1).
Cause (merged tree): origin/main is a release stamp (VERSION 10.4.0) and the PR adds a claim for config_flow in tests/golden/claimed_drift.txt (+ edits tests/golden/config_flow.json) -> "STAMPED WITH CLAIMS". The claim belongs to the pre-stamp release; the PR needs its claims reconciled with main's stamp.

Last 60 lines of env_drift output:
==========================================================================
DRIFT BASELINE CACHE MISS (no entry for this key) -- capturing e6591256e96d350973bd435bed1cd99465754a54 from scratch
  key       a8d6869df3ad0de6ed6ea15c087a8df4919fedbc983a3ab56b971ca68e7a7b47
  entry     /root/.cache/heatpump_optimizer/drift-baseline/a8d6869df3ad0de6ed6ea15c087a8df4919fedbc983a3ab56b971ca68e7a7b47.json
    baseline_commit  8fa45daa2ed9
    baseline_tree    049625f712da
    cache_format     391552c099c1
    driver_sha256    f986f99533ba
    environment      6c0b911d7e89
    interpreter      2c0d5a52c59a
    mode             5cf7504d9781
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         a9c7fbf15750
    platform         442a8de2c85b
    sensitive        541346c5f2b4
==========================================================================
STAMPED WITH CLAIMS: VERSION moves 10.3.1 ->
10.4.0, so this tree is a release stamp, and a stamp moves no
fixture. tests/golden/claimed_drift.txt still claims
  config_flow

Those claims describe the diff of the release being closed, not this
commit. Leaving them makes them the next branch's inherited list and
turns main red for whoever forks it next.

Empty the claim list (keep the '# claims-for:' line at
10.4.0 and any '# may-drift:' lines). tools/release/stamp.py does
this for you, and stamping by hand is what this check exists to catch.
