#!/bin/bash
# Run from tree root: brief_lint.mjs (no-arg CI path, with its acceptance) under
# two hand mutations of the two refusals CLAUDE.md names ("a literal metric or
# a stated count the tree answers is an error"). RESULT rc_<arm>=<rc>.
f=tools/policy/brief_lint.mjs
arm() { local n="$1" a="$2"; if [ -n "$a" ]; then python3 - "$f" "$a" <<'P'
import sys; p,a=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1, a; open(p,'w').write(s.replace(a,"    continue; "+a.lstrip()))
P
fi; out=$(timeout 900 node $f 2>&1); rc=$?; echo "RESULT rc_$n=$rc"; printf '%s\n' "$out" | grep -m3 "FIXTURE VACUOUS\|pins missing" | sed 's/^/  /'; git checkout -q -- $f; }
arm metric_emptied "    add('error', 'metric', \`'\${m[1]}"
arm counts_emptied "    add('error', 'counts', \`\${f.message}"
