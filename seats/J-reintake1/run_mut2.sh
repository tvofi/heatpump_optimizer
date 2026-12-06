cd $HOME/j-mut2; export PYTHONPATH=tests/hastub
for t in ha_contract features_surface features; do
  python3 tests/$t.py > $HOME/judge/mut2_$t.out 2>&1; echo "$t rc=$?"
done
echo MUT2DONE
