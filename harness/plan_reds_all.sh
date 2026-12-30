. <HOME>/run/env.sh
for t in main tri-a5 base; do
  cd <HOME>/w/$t; echo "=== $t $(date +%T)"
  unset TESTFILE; [ $t = base ] && export TESTFILE=<HOME>/w/head/tests/features_plan.py
  if [ $t = none ]; then S=("the work is bounded" "hot water stays served" "reuse and the tank walk" "and the choice is live" "reference from its held state" "R12 two-tank arms hold")
  else S=("serves the hot water in every cell" "is not heated on to the day" "nor is a 1000 L" "pays for the hold a combi" "every price is 0" "the work is bounded" "hot water stays served" "reuse and the tank walk" "and the choice is live" "reference from its held state" "R12 two-tank arms hold"); fi
  for s in "${S[@]}"; do timeout 600 python <HOME>/pub/harness/plan_reds.py run "$s" 2>&1 | grep -E "^(ok |FAIL|ABSENT)|Error|Traceback" | tail -4; done
done
echo DONE
