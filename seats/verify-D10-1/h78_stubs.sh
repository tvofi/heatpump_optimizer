#!/bin/bash
# D10-s1-78, independent. METRIC: exit code and failing checks of the ruler's own entry point (typing_ruler.py --mypy), not of
# check_pins alone, in (a) the CI lock's env, (b) that env + homeassistant-stubs, (c) the finder's symlinked env without them,
# and (d) whether mypy's first line in (b) still exposes the fault.   Needs mk_typing_env.sh.   RUN: bash h78_stubs.sh
W=$HOME/work; O=$(mktemp -d)
cat > $O/mk.py <<'P'
import sys, pathlib; sys.path[:0]=[".","dev/audit/rounds/round13/D10/s1-twin"]
import typing_ruler_stubs_check as t; print(t._build_clean_venv(pathlib.Path(sys.argv[1]), {"homeassistant-stubs"}))
P
C=$(cd $W/tree-stubs-drop && $W/typ-stubs/bin/python3 $O/mk.py $O)
for t in clean-none stubs-none stubs-drop; do find $W/tree-$t -name "._*" -type f -size -5k -delete; done  # AppleDouble files of the box tarball, not repository files: count_suppressions dies on them
export PYTHONDONTWRITEBYTECODE=1
go(){ (cd $W/$2 && env -u PYTHONPATH -u MYPYPATH "$3" tests/typing_ruler.py --mypy > $O/$1.log 2>&1); echo "RESULT ruler_rc[$1]=$? exit_code"
 echo "RESULT error_lines[$1]=$(grep -c ': error:' $O/$1.log) count"; grep -vE ': (error|note):|^ *(ok|PASS)' $O/$1.log | cut -c1-260 | tail -n 9 | sed "s/^/  [$1] /"; grep -m2 ': error:' $O/$1.log | cut -c1-220 | sed "s/^/  [$1] /"; }
go lock-env tree-clean-none $W/typ-clean/bin/python3 > $O/a & go stubs-env tree-stubs-none $W/typ-stubs/bin/python3 > $O/b & go finder-dropped-env tree-stubs-drop $C > $O/c & wait
cat $O/a $O/b $O/c; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"
echo "RESULT stubs_in_ci_lock=$(grep -cE '^homeassistant-stubs' $HOME/audit-r13-baseline/tests/requirements-typing.txt) count"; rm -rf "$O"
