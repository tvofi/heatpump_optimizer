#!/bin/bash
# D5-s6-01, the verifier's own read-back: a real `git merge` of two branches that each append one _rca entry.
# metric: per arm, `git merge` exit code, conflict-marker lines, and how many of the two new entries the file parses with
# usage: register_real_merge.sh <export root>      arms: driver / no driver / driver with a final newline
set -u
ROOT=$(cd "$1" && pwd); R=dev/audit/config/bugclasses.json
arm() { # <name> <driver 0|1> <newline 0|1>
  local T; T=$(mktemp -d); mkdir -p "$T/tools/merge" "$T/dev/audit/config" "$T/tests"
  cp "$ROOT"/tools/merge/*.py "$T/tools/merge/"; cp "$ROOT/.gitattributes" "$T/"; cp "$ROOT/$R" "$T/$R"
  [ "$3" = 1 ] && [ -n "$(tail -c1 "$T/$R")" ] && echo >> "$T/$R"
  cd "$T" || exit 2; git init -q -b main; git config user.name v; git config user.email v@e
  if [ "$2" = 1 ]; then git config merge.ledgermerge.driver "python3 tools/merge/ledger_merge.py %O %A %B %P"; python3 tools/merge/ledger_merge.py --install >/dev/null 2>&1; fi
  git add -A -f; git commit -qm base
  for b in a b; do
    git checkout -q -b $b main
    python3 - "$R" "$b" <<'E'
import json, sys
p, b = sys.argv[1:]; t = open(p, encoding="utf-8").read(); d = json.loads(t); r = d["_rca"]
if isinstance(r, dict): r["ZZ-" + b] = dict(next(iter(r.values()))) if isinstance(next(iter(r.values())), dict) else "x" + b
else: r.append({"id": "ZZ-" + b})
for ascii_only in (True, False):
    for ind in (1, 2, None):
        if json.dumps(json.loads(t), indent=ind, ensure_ascii=ascii_only) == t.rstrip("\n"):
            open(p, "w", encoding="utf-8").write(json.dumps(d, indent=ind, ensure_ascii=ascii_only) + ("\n" if t.endswith("\n") else "")); raise SystemExit
raise SystemExit("no writer format round-trips")
E
    git commit -qam $b
  done
  git merge -q a >/dev/null 2>"$T/err"; rc=$?; m=$(grep -c '^<<<<<<<\|^>>>>>>>' "$R")
  k=$(python3 -c "import json;d=json.load(open('$R'));print(sum('ZZ-'+x in json.dumps(d['_rca']) for x in 'ab'))" 2>/dev/null || echo unparseable)
  echo "RESULT $1 merge_rc=$rc markers=$m new_entries=$k driver='$(git config merge.ledgermerge.driver)'"
}
arm driver 1 0; arm no_driver 0 0; arm driver_newline 1 1
