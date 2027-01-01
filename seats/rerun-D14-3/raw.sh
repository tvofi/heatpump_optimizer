cd $HOME/work/tree14
for h in ratchet_slack ledger_commands; do
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/$h.py > $HOME/work/raw_$h.txt 2>&1; echo "rc=$?" >> $HOME/work/raw_$h.txt
done
