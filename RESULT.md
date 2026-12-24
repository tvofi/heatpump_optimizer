# main-47d1ccda-c part c: full gate, quarter 3
head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
gate: GATE_SCOPE=full GOLDEN_MODE=drift GOLDEN_REF=origin/main, PREPR_SKIP_* unset, RUN_PART unset
quarter 3 = steps 23-33 of 45 non-stress steps (count split, durations not measured)
order note: units 1-31 (env_drift --claims-only .. deployment_shape), golden 32-34 (env_drift --all, arch_score, arch_score_head), e2e 35-44 (validate .. card_drift), harness_headers 45 (stress lane; stress.py excluded, part g)
commands and rc:
  manual_plan rc=NOT RUN :: python3 tests/manual_plan.py
  open_meteo rc=NOT RUN :: python3 tests/open_meteo.py
  solar_alignment rc=NOT RUN :: python3 tests/solar_alignment.py
  guard_pins rc=NOT RUN :: python3 tests/guard_pins.py
  debug_collect rc=NOT RUN :: python3 tests/debug_collect.py
  finite_boundary rc=NOT RUN :: python3 tests/finite_boundary.py
  class_ratchet rc=NOT RUN :: python3 tests/class_ratchet.py
  layout rc=NOT RUN :: python3 tests/layout.py
  deployment_shape rc=NOT RUN :: python3 tests/deployment_shape.py
  env_drift_all rc=NOT RUN :: python3 tests/env_drift.py --all origin/main
  arch_score rc=rc=0 :: python3 tests/arch_score.py
FAIL lines:
VERDICT: RUNNING solar_alignment
