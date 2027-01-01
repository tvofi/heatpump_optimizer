cd $HOME/audit-r13-baseline
for k in 1 2; do python3 tools/audit/judge_batch.py --input $HOME/rerun-D17-2/INPUT.json --label rerun-D17-2 --shard $k/2 --out-json $HOME/rerun-D17-2/rows$k.json --out-md $HOME/rerun-D17-2/rows$k.md; done
for c in F1 F2; do echo "== $c"; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py $c; done > $HOME/work/cells.log 2>&1
touch $HOME/done-batch3
