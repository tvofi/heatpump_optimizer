#!/bin/bash
# verify-D10-2: D10-s3-71. Own definition: mypy --strict [import-untyped]/[import-not-found] errors on scipy over the whole package,
# (a) with the project's pinned scipy-stubs, (b) the same toolchain without them; plus a seeded misuse of scipy.optimize.minimize under each.
# Run from the repo root: bash $HOME/verify-D10-2/v_scipy_types.sh <typing venv>.  Expected a=0, b>0.  Machine: linux x86_64, 4 CPU.
VT=$1; W=$(mktemp -d); cp -r custom_components $W/; P=$W/custom_components/heatpump_optimizer
printf '\n\ndef _probe() -> None:\n    import scipy.optimize as so\n    so.minimize(1, no_such_argument=2)\n' >> $P/dhw_planner.py
SP=$($VT/bin/python -c 'import site;print(site.getsitepackages()[0])'); mkdir $W/nostubs
for x in $SP/*; do b=$(basename $x); case $b in scipy-stubs|scipy_stubs*) ;; *) ln -s $x $W/nostubs/$b;; esac; done
run(){ (cd $W && "$@" $VT/bin/python -m mypy --strict --cache-dir $W/c$RANDOM -p custom_components.heatpump_optimizer 2>&1); }
run env > $W/a.txt & 
(cd $W && PYTHONPATH=$W/nostubs $VT/bin/python -S -c "import sys;sys.path.insert(0,'$W/nostubs');from mypy.main import main;main(args=['--strict','--no-site-packages','--cache-dir','$W/cb','-p','custom_components.heatpump_optimizer'])" > $W/b.txt 2>&1) &
wait
for a in a b; do echo "ARM $a"; grep -E 'scipy|no_such_argument|_probe|call-overload' $W/$a.txt | cut -c1-220 | head -6; tail -1 $W/$a.txt | cut -c1-200
echo "RESULT scipy_import_errors_$a=$(grep -cE 'import-(untyped|not-found).*|library stubs.*scipy' <(grep scipy $W/$a.txt)) count"; done
echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"
