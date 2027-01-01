#!/bin/bash
# D10-s1-76, independent. METRIC: does pip resolve each requirement form under Home Assistant's own package_constraints.txt
# (1 = resolves), at the hacs.json floor 2025.6.0 and at 2026.12.4.   RUN: bash h76_pins.sh
# Real HA installs custom requirements with that file as the constraint, so an unresolvable pin means the integration cannot load.
set -o pipefail; W=$(mktemp -d); PY=$HOME/work/typ-clean/bin/python3
cp $HOME/work/typ-clean/lib/python3.14/site-packages/homeassistant/package_constraints.txt $W/2026.12.4.txt
$PY -m pip -q download --disable-pip-version-check --no-deps --only-binary :all: --python-version 3.13.2 -d $W homeassistant==2025.6.0 \
 && $PY -I -c "import zipfile,glob,sys;open(sys.argv[1]+'/2025.6.0.txt','wb').write(zipfile.ZipFile(glob.glob(sys.argv[1]+'/*.whl')[0]).read('homeassistant/package_constraints.txt'))" $W
[ -s $W/2025.6.0.txt ] || { echo "floor constraints not fetched: no result"; exit 1; }
one(){ grep -E '^(numpy|scipy)\b' $W/$1.txt > $W/$1.c; pv=3.14; [ $1 = 2025.6.0 ] && pv=3.13.2
 if $PY -m pip -q install --disable-pip-version-check --dry-run --ignore-installed --no-deps --only-binary :all: --python-version $pv --target $W/t-$1-$RANDOM -c $W/$1.c "$2" > $W/o-$1-$2 2>&1; then r=1; else r=0; fi
 echo "RESULT resolves[HA $1][$2]=$r flag   (constraint: $(tr '\n' ' ' < $W/$1.c)) $(grep -m1 -iE 'conflict|no matching|ERROR' $W/o-$1-$2)"; }
for h in 2025.6.0 2026.12.4; do for r in 'numpy>=1.24.0' 'scipy>=1.10.0' 'numpy==2.5.5' 'numpy==2.3.2' 'numpy==2.2.6'; do one $h "$r" & done; done; wait
rm -rf "$W"
