head=84d758181f660e157d983181df6d8ce2400ad6d0
target=84d758181f660e157d983181df6d8ce2400ad6d0
main=f9d635d981b8afb2b3c771f0dd48fb6ca77b8244
tree=201d534c8c4e193fb070f16fe9b82be2f8be8bb7
merge=9b3485722405e881e11eb0d924b2d73c795c2f19
steps:
  gate:run.sh rc=1 :: ./tests/run.sh
  stress.py rc=0 :: python3 tests/stress.py
  structure.py rc=0 :: python3 tests/structure.py
  class_ratchet.py rc=0 :: env PYTHONPATH=tests/hastub python3 tests/class_ratchet.py
  policy_lint rc=0 :: node tools/policy/policy_lint.mjs
  brief_lint rc=0 :: node tools/policy/brief_lint.mjs
  closure no-copies rc=0 :: python3 tests/closure.py no-copies
  mutation_table rc=0 :: python3 tests/mutation_table.py --scope changed --base origin/main --max 0
FAIL lines:
  FAIL gate:run.sh rc=1
not run: run terminated early (TERM)
VERDICT: FAIL
