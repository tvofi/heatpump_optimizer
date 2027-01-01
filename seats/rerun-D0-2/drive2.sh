R=$HOME/rerun-D0-2; cd $HOME/audit-r13-D0-s2; export TMPDIR=$HOME/work/tmp PYTHONPATH=tests/hastub
S=dev/audit/rounds/round13/D0/s2-twin
echo "== retake 71"; uptime; python3 $S/f1_hold_schedule_coupling.py --mode open-6h --out $TMPDIR/retake_71.jsonl | grep '^RESULT'
echo "== pert 71"; python3 $R/pre.py 71 $S/f1_hold_schedule_coupling.py --mode open-6h --out $TMPDIR/pert_71.jsonl | grep '^RESULT'
echo "== pert 72"; python3 $R/pre.py 72 $S/f2_commit_zero_floor.py --mode open --profiles winter_typical,winter_extreme,winter_narrow,winter_moderate,flat --weathers shoulder,winter_cold --dhw no-dhw --plants flow-setpoint-behind-valve --out $TMPDIR/pert_72.jsonl | grep '^RESULT'
echo "== pert 73"; python3 $R/pre.py 73 $S/f3_run_bounds_dhw_headroom.py --quick --out $TMPDIR/pert_73.jsonl | grep '^RESULT'
echo "== pert 74"; python3 $R/pre.py 74 $S/f4_dhw_continuation.py --profiles winter_narrow,winter_moderate,flat --weathers winter_cold --plants wood --out $TMPDIR/pert_74.jsonl | grep '^RESULT'
bash $HOME/seat.sh save $R
echo "== 74 other cells"
python3 $S/f4_dhw_continuation.py --profiles winter_typical --weathers winter_cold --plants flow-setpoint-behind-valve,manual-valve-buffer,wood --out $TMPDIR/extra_74a.jsonl | grep '^RESULT'
python3 $S/f4_dhw_continuation.py --profiles winter_extreme --weathers winter_cold --plants wood --out $TMPDIR/extra_74b.jsonl | grep '^RESULT'
echo "== 01 full"; uptime
for i in 0 1 2 3; do python3 dev/audit/rounds/round13/D0/s2/dhwmove.py --shard $i/4 --out $TMPDIR/full01_$i.jsonl > $HOME/work/full01_$i.log 2>&1 & done
wait; tail -n 4 $HOME/work/full01_*.log
