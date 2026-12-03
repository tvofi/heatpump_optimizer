import sys; sys.path[:0]=["tests","custom_components","tests/hastub"]
import replay
bad=[(n,d) for n,ok,d in replay.controls() if not ok]
tot=len(replay.controls())
print(f"controls {tot} failed {len(bad)}"); [print(" FAIL",n,d[:200]) for n,d in bad]
