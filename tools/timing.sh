# interleaved CPU timing, one job, B twice per round as the null
export PATH=/opt/hpo/venv-ci/bin:$PATH; cd <work>/out
for i in 1 2 3 4 5; do for a in B arms/skipcert arms/tanklaw B2; do t=<work>/$a; [ $a = B2 ] && t=<work>/B
python3 bench.py run --tree $t --rows '^(winter_two_zone_no_dhw|winter_single_dhw|shoulder_two_zone|summer_dhw_only)$' --out ../res/t-$(basename $a)-$i.json --jobs 1 >/dev/null 2>&1; done; done
