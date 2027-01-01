. $HOME/.boxcomms.env
cd $HOME/d9tree-s1 && python3 tools/audit/judge_batch.py --input $HOME/rerun-D9-1/IN-4.json --label rerun-D9-1 --timeout 7200 --out-json $HOME/rerun-D9-1/rows4.json --out-md $HOME/rerun-D9-1/rows4.md
bash $HOME/seat.sh save $HOME/rerun-D9-1
echo DRIVE-DONE
