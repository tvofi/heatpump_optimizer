head=3f43df162a603fde60fe3bd13c376b883f46a04e
target=3f43df162a603fde60fe3bd13c376b883f46a04e
main=faedc1c7cf8d660f5900faee71f22c4015e18f80
merged-tree=f9e958e16ab085645dc429d4e2c6eeb71198978b
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 84 of 84 selected steps (82 gated + launch + unread) via selftest_scope.py select --base $(merge-base), run each through tools/ci/selftest_step.sh, 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

merge: origin/main was already an ancestor (merge 'Already up to date'); merged tree == PR head tree.
owed-reds rc=0 (print only; log /tmp/ciL/owed.log)

## run.sh FAILED: python3 tests/entities.py (948s) -- only failing script. Failure lines (a3:*):
152:  [00:35:45] FAILED python3 tests/entities.py (948s)
1845:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1859:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1868:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1878:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1887:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1897:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1906:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1916:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1925:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1935:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1944:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1957:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
1966:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
2508:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
2558:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
2576:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
2667:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
2724:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
3464:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
3474:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
4306:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5172:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5182:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5192:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5202:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5212:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5222:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5238:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession
5590:  File "/tmp/ciw/tests/hastub/homeassistant/helpers/aiohttp_client.py", line 5, in async_get_clientsession

NOTE: a3:roster reports '1 registered, 84 in the committed collect() roster' and a3:* FAILs name fixtures like sensor.x / sensor.not_ours; may be an env effect or a real regression -- not established by this run. Not re-run.

## last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only faedc1c7cf8d660f5900faee71f22c4015e18f80
       5s  python3 tests/closure.py selftest
    1114s  python3 tests/features.py
     273s  python3 tests/features_plan.py
      22s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     948s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     159s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      22s  python3 tests/config_flow_steps.py
      55s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     103s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     509s  python3 tests/env_drift.py --all faedc1c7cf8d660f5900faee71f22c4015e18f80
      66s  python3 tests/arch_score_head.py
      56s  python3 tests/validate.py
      99s  python3 tests/edge.py
     102s  python3 tests/backtest.py
     321s  python3 tests/boost_drift_replay.py
     170s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     121s  node tests/card.mjs
       6s  node tests/card_drift.mjs faedc1c7cf8d660f5900faee71f22c4015e18f80
     488s  python3 tests/stress.py
     142s  python3 tests/harness_headers.py
    3470s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
