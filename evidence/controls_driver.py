import sys
sys.path[:0] = [sys.argv[1] + "/tests/hastub", sys.argv[1] + "/tests"]
import replay
res = replay.controls()
bad = [r for r in res if not r[1]]
print(f"controls {len(res)} checks, {len(bad)} failed")
for r in bad: print("FAIL", r[0], r[2])
for r in res:
    if "cap_read" in r[0] or "reads_the_replay_job" in r[0]: print("  ", "PASS" if r[1] else "FAIL", r[0], r[2])
print("real tests.yml cap:", replay.replay_timeout_minutes(replay.REPLAY_WORKFLOW.read_text()))
