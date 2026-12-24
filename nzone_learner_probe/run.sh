#!/bin/bash
# bash nzone_learner_probe/run.sh features|suites|cycle|typing, or: mut BASE K/N -- one line per script or site, its failures under it
export PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1; PY=${PY:-python3}; O=$(mktemp -d)
one() { t=$SECONDS; tz=; [ "$1" = tests/dst_checks.py ] && tz=Europe/Stockholm; ${tz:+env HASTUB_TZ=$tz} "$PY" "$1" > "$O/out.txt" 2>&1; rc=$?; echo "$1 rc $rc ok $(grep -cE '^ *ok' "$O/out.txt") fail $(grep -cE '^ *FAIL' "$O/out.txt") $((SECONDS - t)) s"
  grep -E '^ *FAIL' "$O/out.txt" | cut -c1-600 | head -40; [ $rc -ne 0 ] && tail -15 "$O/out.txt" | cut -c1-400; }
git log -1 --format='tree %H'
case "$1" in
  features) one tests/features.py ;;
  cycle) one tests/features_cycle.py; one tests/features_model.py ;;
  suites) for f in features_actuation features_inputs features_surface features_plan entities guard_pins dst_checks env_drift structure doc_claims typing_ruler class_ratchet finite_boundary assistant harness_headers; do [ -f "tests/$f.py" ] && one "tests/$f.py"; done ;;
  mut) "$PY" nzone_learner_probe/mut_p2.py "$2" "$3" ;;
  typing) python3 tests/typing_ruler.py --print-requirements > "$O/req.txt"; python3 -m venv "$O/v" && "$O/v/bin/pip" -q install -r "$O/req.txt" 2>&1 | tail -3
    env -u PYTHONPATH "$O/v/bin/python" tests/typing_ruler.py --mypy 2>&1 | tail -60 ;;
esac
