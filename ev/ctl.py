import sys
sys.path.insert(0, "tests")
import replay
r = replay.controls()
bad = [n for n, ok, _ in r if not ok]
print("controls", len(r), "failed", len(bad), bad)
