one(){ echo "=== $1 [$2] $3"; (cd $2 && bash -c "$3" 2>&1 | tail -60; echo "rc=${PIPESTATUS[0]}"); }
B=$HOME/audit-r13-baseline; H=$HOME/work/hist; P="PYTHONPATH=tests/hastub"; V=$HOME/venv-ci/bin/python3; D=dev/audit/rounds/round13/D9
one D9-s3-02-pert $B "$P python3 $D/s3/family_cpu_2x.py --factor 4"
one D9-s3-03-pert $B "$P python3 $D/s3/release_dhw_house.py --meter-steps"
bash $HOME/rerun-D9-2/hist.sh
one D9-s3-03-null $H "python3 tools/replay/release_speed.py v12.0.0 HEAD --rounds 3"
one D9-s3-04-run $H "$P python3 $D/s3/valve_drift.py"
one D9-s3-04-pert $H "$P python3 $D/s3/valve_drift.py 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
one D9-s3-73-run $H "$P $V $D/s3-twin/m2_d9_solves_reach.py"
one D9-s3-75-hist $H "$P $V $D/s3-twin/m2_instruments_check.py"
