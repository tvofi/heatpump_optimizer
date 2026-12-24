VERDICT: INCOMPLETE
head=197f4dc99ba65d067d8679bf2585fd6625947284
target=197f4dc99ba65d067d8679bf2585fd6625947284
main=fcaf97616798c9131a3a7b589566bb563748ab0b
tree=7135f872dc4be8a1b924b90ba66ea869d646cbe0
Planned commands:
  env_drift --claims-only origin/main rc=0
  tests/run.sh GOLDEN_MODE=drift rc=1
  structure.py rc=0
  class_ratchet.py rc=0
  coverage (ci.yml coverage job) rc=NOT RUN
  mutation_table.py --base origin/main --max 0 rc=0
  wave-script: check-wave-script.mjs rc=0
  wave-script: agreement_py.py rc=0
  wave-script: agreement.mjs --py-json rc=0
  wave-script: agreement.mjs --self-test rc=0
  wave-script: fold_ledger --self-test rc=0
  wave-script: fold_ledger check rc=0
  instrument self-tests selected by the diff rc=NOT RUN
  policy_lint.mjs rc=0
  closure.py no-copies rc=0
  stress.py rc=0
  finite_boundary.py rc=0
FAIL: tests/run.sh GOLDEN_MODE=drift rc=1
Log: /root/ciproxy-out/log.txt
VERDICT: NOT RUN
