#!/bin/bash
# Drive every self-test arm of a dev/audit/harnesses file in the private clone.
O=$(cd "$(dirname "$0")" && pwd); cd "$O/tree"
git checkout -q -f --detach 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
export PYTHONPATH=tests/hastub:custom_components:tests HPO_PLANDATA=$(mktemp -d)/plandata.json
: >> "$O/selftests.tsv"
while read -r f; do grep -q "^$f	" "$O/selftests.tsv" && continue
  flag=--self-test; grep -q -- '--selftest' "$f" && ! grep -q -- '--self-test' "$f" && flag=--selftest
  case "$f" in *.py) cmd=(python3 "$f" "$flag");; *.mjs) cmd=(node "$f" "$flag");; *.sh) cmd=(bash "$f" "$flag");; esac
  s=$(date +%s); out=$(GH_TOKEN= timeout 90 "${cmd[@]}" 2>&1 < /dev/null); rc=$?; e=$(date +%s)
  last=$(printf '%s' "$out" | grep -v '^\s*$' | tail -1 | tr '\t' ' ' | cut -c1-200)
  printf '%s\t%s\t%s\t%ss\t%s\n' "$f" "$flag" "$rc" "$((e-s))" "$last" >> "$O/selftests.tsv"
done < "$O/selftest_files.txt"
git status --short > "$O/selftests_dirty.txt"
git checkout -q -f --detach 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; git clean -fdq
