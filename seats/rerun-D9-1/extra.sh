cd $HOME/d9tree-s1 && PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1-twin/wood_valved_cost.py --perturb wood_share_fast_r1 | tee $HOME/rerun-D9-1/out/D9-s1-71.fast_r1.log
cd $HOME/d9tree-s2 && PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round13/D9/s2-twin/h_rss.py --mode worker --fixture owner --no-solve | tee $HOME/rerun-D9-1/out/D9-s2-72.worker-null.log
echo EXTRA-DONE
