cd $HOME/j-main; export PYTHONPATH=tests/hastub
for c in winter_typical winter_moderate flat; do
  D0S1_OUT=$HOME/judge/d0out python3 dev/audit/rounds/round11/D0/s1/race.py --cell optimizer.py/$c/twozone-dhw-24h 2>&1 | grep -E "RESULT|Error|Traceback" | sed "s/^/[$c] /"
  D0S1_OUT=$HOME/judge/d0outp python3 dev/audit/rounds/round11/D0/s1/race.py --cell optimizer.py/$c/twozone-dhw-24h --perturb thermostat-anchor 2>&1 | grep -E "RESULT|Error|Traceback" | sed "s/^/[$c perturb] /"
done
echo D0DONE
