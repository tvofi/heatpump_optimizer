#!/bin/bash
for h in D2/s2-twin/d2_s2_77_quiet_windows_hz_standby D2/s4-twin/m5_tank_fall D2/s4-twin/m5_draw_range D2/s4/standby_quantised D2/s4/draw_censored D2/s4-twin/m5_cross_covariate D14/s1-twin/detect_p10_coupling_loop; do
 echo "### $h"; PYTHONPATH=$PWD:$PWD/custom_components:$PYTHONPATH timeout 900 python3 /srv/ci/fix/rll2/judge/reports-judge-pass1/$h.py 2>&1 | tail -25 | cut -c1-240; done
echo "### items"; PYTHONPATH=$PWD:$PWD/custom_components:$PYTHONPATH timeout 900 python3 /srv/ci/fix/rll2/judge/reports-judge-pass1/D14/s1-twin/detect_r13_full2_items.py --perturb 2>&1 | tail -25 | cut -c1-240
