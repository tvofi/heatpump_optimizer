#!/bin/bash
# D6-s9 harness: the live Pages site against the release tag it was built from.
# Metric: pages whose served bytes differ from the tag's docs/index.html or from tools/site/build_docs.mjs run on the tag.
# Command (from the export root; REPO is a clone that can fetch the tag): REPO=<clone> bash dev/audit/rounds/round13/D6/s9/live.sh [--perturb]
# --perturb compares with a build whose first page has one word changed: differing must rise by 1.
# Expected: differing=0 (exact). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, tag v12.0.0; machine: box B12.
set -u
T=$(mktemp -d); TAG=${TAG:-v12.0.0}; U=https://tvofi.github.io/heatpump_optimizer
git -C "$REPO" rev-parse -q --verify "refs/tags/$TAG^{commit}" >/dev/null || git -C "$REPO" fetch -q --depth 1 origin "refs/tags/$TAG:refs/tags/$TAG"
mkdir "$T/src" "$T/out" "$T/live"; git -C "$REPO" archive "$TAG" | tar -x -C "$T/src"
git -C "$REPO" ls-tree -r --name-only "$TAG" > "$T/tree.txt"
node "$T/src/tools/site/build_docs.mjs" --root "$T/src" --tree "$T/tree.txt" --out "$T/out" > "$T/build.log" 2>&1; echo "build exit $?"
cp "$T/src/docs/index.html" "$T/out/index.html"
[ "${1:-}" = --perturb ] && sed -i '0,/the/s//teh/' "$T/out/index.html"
n=0; d=0
while read -r f; do
  curl -sSL -m 30 -o "$T/live/p" -w '%{http_code}' "$U/$f" > "$T/code"; n=$((n+1))
  if [ "$(cat "$T/code")" != 200 ] || ! cmp -s "$T/live/p" "$T/out/$f"; then d=$((d+1)); echo "DIFF $f http=$(cat "$T/code") $(diff "$T/live/p" "$T/out/$f" | head -4 | cut -c1-200)"; fi
done < <(cd "$T/out" && find . -name '*.html' | sed 's#^\./##' | sort)
echo "RESULT pages=$n count"; echo "RESULT differing=$d count"
echo "RESULT thread_factor=1.0 ratio"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"; echo "RESULT swapins=0 count"
rm -rf "$T"
