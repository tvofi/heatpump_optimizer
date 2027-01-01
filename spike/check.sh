# run from the tree: structure, score and behaviour side by side
(python3 tests/structure.py 2>&1 | grep -E '^FAIL|REFUSED' ; echo structure read) &
(python3 tools/audit/archscore/vector.py "$PWD" > "$1/v1.json" 2>/dev/null; python3 tools/audit/archscore/score.py --delta "$1/v0.json" "$1/v1.json" | tr -d '\n'; echo) &
python3 spike/measure.py 2>&1 | cut -c1-200 > "$1/m.txt" &
wait
