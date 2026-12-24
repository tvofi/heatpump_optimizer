#!/bin/bash
# reviewer's mutants of the follow_plant repair, one copy each, against tests/features_model.py, 3 at a time
# usage: mutants_r3.sh <head tree> <workdir>
H=$1; W=$2
run(){ n=$1; f=$2; old=$3; new=$4; d=$W/$n; rm -rf "${d:?}"; mkdir -p $d; (cd $H && git archive HEAD custom_components tests dev tools | tar -x -C $d)
 F="$d/custom_components/heatpump_optimizer/$f" OLD="$old" NEW="$new" python3 -I -c 'import os
p=os.environ["F"];s=open(p).read();o=os.environ["OLD"];assert s.count(o)==1,(o,s.count(o));open(p,"w").write(s.replace(o,os.environ["NEW"]))' || { echo "RESULT $n: NOT APPLIED"; return; }
 (cd $d && PYTHONPATH=tests:tests/hastub python3 tests/features_model.py > out.txt 2>&1; rc=$?; echo "RESULT $n: rc $rc; $(grep -m2 -E '^ *FAIL|Error' out.txt | cut -c1-150 | tr '\n' '|')"); }
run inert sysid.py '        """Seed a waiting experiment again from' '        """Seed a waiting experiment afresh from' &
run load_publish_dropped coordinator.py '        self._refresh_model_corrections()  # published at the read like the scalars above; a restored fit is seeded from it' '        pass' &
run follow_dropped coordinator.py '        self._sysid.follow_plant(_ctx_of(self)._thermal_params)' '        pass' &
wait
run press_wait_thermal_dropped coordinator.py 'for store in (coord._accuracy_store, coord._thermal_learning_store):' 'for store in (coord._accuracy_store,):' &
run started_reseeded sysid.py 'if self.phase == PHASE_ARMED and (why := self.seed_from_plant' 'if self.active and (why := self.seed_from_plant' &
run stand_down_dropped sysid.py '            self.abort(why)' '            pass' &
wait
run publish_after_follow coordinator.py '        _publish_params(self, **self._model_corrections(dt_util.now()))
        self._sysid.follow_plant(_ctx_of(self)._thermal_params)' '        self._sysid.follow_plant(_ctx_of(self)._thermal_params)
        _publish_params(self, **self._model_corrections(dt_util.now()))' &
wait
