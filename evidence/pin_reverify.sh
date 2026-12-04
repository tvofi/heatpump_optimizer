cd $1/wt
while read f; do
  a=$(python3 -c 'import json,sys;d=json.load(open(sys.argv[1]));print(d["anchor"]+"\t"+d["killed_by"])' "$f")
  anchor=${a%%$'\t'*}; drv=${a##*$'\t'}
  r=$(timeout 600 env PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor "$anchor" --scripts "$drv" 2>&1 | grep -E 'PIN RE-VERIFICATION|REFUSED' | head -1)
  echo "$anchor | $drv | $r"
done < $1/pins.txt > $1/pins.out
echo DONE >> $1/pins.out
