# interleaved: one repeat of each tree in turn
for i in $(seq 1 11); do
  for n in head head2 before old main; do
    (cd $HOME/wt/$n && PYTHONPATH=tests/hastub timeout 600 python3 $HOME/brc/worker-extra.py) > $HOME/brc/extra-$n-$i.log 2>&1
    echo "repeat $i $n rc=$? load=$(cut -d' ' -f1 /proc/loadavg)" >> $HOME/brc/drive-extra.log
  done
done
