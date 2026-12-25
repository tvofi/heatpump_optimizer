S=TMP; cd $S || exit 1; rm -f extra.txt
for k in $(seq 1 40); do
  python3 A4/exp/e1/mkfeat.py $S || break; PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout 100 python3 tests/e1_feat.py > A4/exp/e1/feat_null.log 2>&1
  echo "k=$k rc=$? ok=$(grep -cE '^ *ok' A4/exp/e1/feat_null.log)"
  n=$(grep -oE "NameError: name '[^']+'" A4/exp/e1/feat_null.log | tail -1 | cut -d"'" -f2)
  [ -z "$n" ] && break; grep -qx "$n" extra.txt 2>/dev/null && { echo stuck $n; break; }; echo $n >> extra.txt
done
tail -5 A4/exp/e1/feat_null.log | cut -c1-300
