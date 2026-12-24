#!/bin/bash
# bash cycle_surface_probe/run.sh features|suites|cycle|typing, or: null BASE HEAD -- one line per script or site, its failures under it
export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1; PY=${PY:-python3}; O=$(mktemp -d)
one() { t=$SECONDS; tz=; [ "$1" = tests/dst_checks.py ] && tz=Europe/Stockholm; ${tz:+env HASTUB_TZ=$tz} "$PY" "$1" > "$O/out.txt" 2>&1; rc=$?; echo "$1 rc $rc ok $(grep -cE '^ *ok' "$O/out.txt") fail $(grep -cE '^ *FAIL' "$O/out.txt") $((SECONDS - t)) s"
  grep -E '^ *FAIL' "$O/out.txt" | cut -c1-600 | head -40; [ $rc -eq 0 ] || tail -15 "$O/out.txt" | cut -c1-400; return $rc; }
git log -1 --format='tree %H'
case "$1" in
  features) one tests/features.py ;;
  cycle) one tests/features_cycle.py; one tests/features_model.py; one tests/manual_plan.py ;;
  suites) for f in features_actuation features_inputs features_surface features_plan entities guard_pins dst_checks env_drift structure doc_claims typing_ruler class_ratchet finite_boundary assistant harness_headers; do [ -f "tests/$f.py" ] && one "tests/$f.py"; done ;;
  typing) python3 tests/typing_ruler.py --print-requirements > "$O/req.txt"; python3 -m venv "$O/v" && "$O/v/bin/pip" -q install -r "$O/req.txt" 2>&1 | tail -3
    env -u PYTHONPATH "$O/v/bin/python" tests/typing_ruler.py --mypy 2>&1 | tail -60 ;;
  null) for r in "$2" "$3"; do d="$O/$r"; mkdir -p "$d"; git archive "$r" custom_components tests/hastub tests/harness.py tests/plants.py tests/profiles.py | tar x -C "$d"
    echo "tree $r"; (cd "$d" && PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 "$PY" "$OLDPWD/cycle_surface_probe/whole_solves.py" "$O/$r.json" 2>&1 | tail -16); done
    "$PY" -c 'import json,sys; a,b=(json.load(open(f)) for f in sys.argv[1:]); [print(k, "fields", len(a[k]), "differ", [f for f in a[k] if a[k][f] != b[k].get(f)]) for k in a]' "$O/$2.json" "$O/$3.json" ;;
esac
