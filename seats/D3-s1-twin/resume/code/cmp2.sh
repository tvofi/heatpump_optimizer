D=@SECOND@; export HOME=$D/home D3_ROOT=$D D3_TREES=$D/ D3_CLASS=second PYTHONPATH=tests/hastub
git -C $D/repo update-ref refs/remotes/origin/main 371bff4f1b403d40a307716fa81c9fc435ead14c
for k in 0 1 2 3 4 5 6 7; do cd $D/w$k; TMPDIR=$D/tmp$k HPO_PLANDATA=$D/tmp$k/plandata setsid nohup nice -n 15 @SECONDVENV@/venv-ci/bin/python3 $D/bin/pass2.py compare $D/bin/cmp2.json $k 8 > $D/work/logs/cmp-$k.log 2>&1 < /dev/null & done
sleep 60; cat $D/work/logs/cmp-*.log; cat $D/work/compare.jsonl | cut -c1-200
