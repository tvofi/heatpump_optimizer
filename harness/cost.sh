# Run with BASE and HEAD naming two worktrees (112bd310b5 and 52fc2a7f85). Order: base head head base, twice.
F=tests/replay/synthetic-dhw-only.json
for d in "$BASE" "$HEAD" "$HEAD" "$BASE" "$BASE" "$HEAD" "$HEAD" "$BASE"; do cd "$d"; export PYTHONPATH="$PWD/tests:$PWD/tests/hastub"
  echo "$(git rev-parse --short=10 HEAD) $(python3 tests/replay.py --one $F 2>&1 | grep -oE '"(cpu_ratio|loop_cpu_ratio|ref_ms|loop_ref_ms)": *[0-9.]+' | tr '\n' ' ')"; done
