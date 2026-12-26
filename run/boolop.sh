cd $HOME; rm -rf bo; cp -r wt bo; cd bo; F=custom_components/heatpump_optimizer/dhw_learning.py
python3 - <<'P'
F="custom_components/heatpump_optimizer/dhw_learning.py"; s=open(F).read(); a='if "cooling_rate" in stored and stored.get("cooling_configured") != self.configured:'; assert s.count(a)==1; open(F,"w").write(s.replace(a,a.replace(" and "," or ")))
P
export PYTHONPATH=tests/hastub
for t in features_model features features_cycle features_surface; do [ -f tests/$t.py ] && (timeout 1500 python3 tests/$t.py > $HOME/bo-$t.txt 2>&1; echo "rc $?" >> $HOME/bo-$t.txt) & done; wait; touch $HOME/done-bo
