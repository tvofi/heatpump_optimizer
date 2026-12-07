#!/bin/bash
# reviewer's driver: apply one sed mutant to drift.py, run one test script, restore
cd "$1"; F=custom_components/heatpump_optimizer/drift.py
run(){ name=$1; expr=$2; t=$3; cp $F $HOME/drift.bak; [ -n "$expr" ] && sed -i "$expr" $F
  out=$(PYTHONPATH=tests/hastub timeout 600 python3 $t 2>&1); rc=$?; cp $HOME/drift.bak $F
  echo "MUTANT $name test=$t rc=$rc :: $(echo "$out" | grep -E 'ALL [0-9]+|[0-9]+ of [0-9]+' | tail -1)"; echo "$out" | grep -E '^ *(FAIL|✗)' | head -4; }
run NULL "" tests/features_model.py
run L228_CMP_BOUND '228s/>= self.threshold/> self.threshold/' tests/features_model.py
run L236_CMP_BOUND '236s/<= release_at/< release_at/' tests/features_model.py
run L304_GUARD_OFF '304s/if not self.tripped:/if False:/' tests/features_model.py
run L310_RETURN_DEL '310s/return False/pass/' tests/features_model.py
run NULL "" tests/typing_ruler.py
run L240_RETURN_DEL '240s/return False/pass/' tests/typing_ruler.py
run NULL "" tests/debug_collect.py
run L112_GUARD_OFF '112s/elif isinstance(raw, str) and raw.strip():/elif False:/' tests/debug_collect.py
