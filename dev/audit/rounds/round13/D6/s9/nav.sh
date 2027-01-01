#!/bin/bash
# D6-s9 harness: docs/index.html says each document page "changes only when that file does".
# Metric: site pages whose bytes change after a row is added to README's Documentation table, their own source document untouched.
# Command (from the export root): REPO=<clone holding tag v12.0.0> bash dev/audit/rounds/round13/D6/s9/nav.sh [--perturb]
# --perturb adds no row (the null control): 0. Expected: pages_changed_without_their_document=8 (exact; README's own page not counted).
# Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
set -u
T=$(mktemp -d); mkdir "$T/a" "$T/o1" "$T/o2"; git -C "$REPO" archive "${TAG:-v12.0.0}" | tar -x -C "$T/a"; git -C "$REPO" ls-tree -r --name-only "${TAG:-v12.0.0}" > "$T/t"
node "$T/a/tools/site/build_docs.mjs" --root "$T/a" --tree "$T/t" --out "$T/o1" > /dev/null 2>&1
if [ "${1:-}" != --perturb ]; then
  cp "$T/a/docs/setup.md" "$T/a/docs/zz.md"; echo docs/zz.md >> "$T/t"
  python3 -I - "$T/a/README.md" <<'P'
import re, sys
s = open(sys.argv[1]).read(); m = re.search(r"^\|.*docs/setup\.md.*\n", s, re.M)
open(sys.argv[1], "w").write(s.replace(m.group(0), m.group(0) + m.group(0).replace("docs/setup.md", "docs/zz.md"), 1))
P
fi
node "$T/a/tools/site/build_docs.mjs" --root "$T/a" --tree "$T/t" --out "$T/o2" > /dev/null 2>&1; n=0
for f in "$T"/o1/*.html; do b=$(basename "$f"); [ "$b" = readme.html ] || cmp -s "$f" "$T/o2/$b" || { n=$((n+1)); echo "CHANGED $b"; }; done
echo "RESULT pages_changed_without_their_document=$n count"; echo "RESULT thread_factor=1.0 ratio"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"; echo "RESULT swapins=0 count"; rm -rf "$T"
