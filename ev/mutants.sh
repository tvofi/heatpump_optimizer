#!/bin/bash
# reviewer's mutants of the repair, each in its own copy, against tests/features_model.py, in parallel
# usage: mutants.sh <head tree> <workdir>
H=$1; W=$2
run(){ n=$1; f=$2; old=$3; new=$4; d=$W/$n; rm -rf "${d:?}"; mkdir -p $d; (cd $H && git archive HEAD custom_components tests dev tools | tar -x -C $d)
 F="$d/custom_components/heatpump_optimizer/$f" OLD="$old" NEW="$new" python3 -I -c 'import os
p=os.environ["F"];s=open(p).read();o=os.environ["OLD"];assert s.count(o)==1,(o,s.count(o));open(p,"w").write(s.replace(o,os.environ["NEW"]))' || { echo "RESULT $n: NOT APPLIED"; return; }
 (cd $d && PYTHONPATH=tests:tests/hastub python3 tests/features_model.py > out.txt 2>&1; rc=$?; echo "RESULT $n: rc $rc; $(grep -m2 -E '^ *FAIL|Error' out.txt | cut -c1-170 | tr '\n' '|')"); }
run resume_dropped sysid.py 'sweep=kind == KIND_SWEEP, resume=kind)' 'sweep=kind == KIND_SWEEP)' &
run reseed_dropped coordinator.py '        self._sysid.seed_from_plant(self._sysid.kind, _ctx_of(self)._thermal_params)' '        pass' &
run wait_dropped coordinator.py '        await self._thermal_learning_store.async_wait_for_read()  # the learned house a restored fit is seeded from' '        pass' &
wait
run kind_guard sysid.py 'and kind == self.kind and not self.active' 'and not self.active' &
run probe_gate sysid.py 'if kind == KIND_PROBE and probe is None else (kind, "")' 'if False else (kind, "")' &
wait
