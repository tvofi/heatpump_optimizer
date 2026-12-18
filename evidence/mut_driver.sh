#!/bin/bash
# targeted mutants for the delta's new checks; run from the head worktree
cd "$1"; export PYTHONPATH=$PWD/tests/hastub
RS=custom_components/heatpump_optimizer/room_source.py
PA=custom_components/heatpump_optimizer/pump_arbiter.py
run() { # name file sedexpr script
  cp "$2" /tmp/mut.bak; sed -i "$3" "$2"
  if cmp -s "$2" /tmp/mut.bak; then echo "MUTANT $1 NOT APPLIED"; return; fi
  python3 "$4" > /tmp/mut.out 2>&1; rc=$?
  echo "MUTANT $1 ($4) rc=$rc"; grep -E "FAIL" /tmp/mut.out | cut -c1-200 | head -4
  cp /tmp/mut.bak "$2"
}
run B1-flag-only-dropped $RS '235s/if preset is None:/if preset is None or (preset.stored and not surf):/' tests/features_inputs.py
run B2-surface-only-dropped $RS '235s/if preset is None:/if preset is None or (preset.stored and not flg):/' tests/features_inputs.py
run B3-instant-dropped $RS '235s/if preset is None:/if preset is None or not preset.stored:/' tests/features_inputs.py
run C-zero-release-releases $RS 's/not st.unknown and st.mean_kw > 0.05/not st.unknown and st.mean_kw >= 0.0/' tests/features_inputs.py
run A-observe-writes $PA '1900s/if mode != DUTY_CONTROL or/if mode == "off" or/' tests/features_actuation.py
git status --short custom_components
