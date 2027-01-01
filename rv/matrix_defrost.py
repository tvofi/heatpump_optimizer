"""The finder's matrix (D7-s2 m3_learner_freeze.py), its defrost rows alone: which learner group folds by where in the interval the defrost stood.
METRIC: groups whose answer differs between a defrost standing at the read (level) and one that ended before it (mid).
COMMAND: PYTHONPATH=tests/hastub python3 matrix_defrost.py"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import m3_learner_freeze as M
M.watch(); n = odd = 0
for v, clean, _ in M.cells():
    lv, _ = M.one("defrost", "level", variant=v); md, _ = M.one("defrost", "mid", variant=v)
    for g in clean:
        n += 1
        if (g in lv) != (g in md): odd += 1; print(f"DIFFERS {v}:{g} level={'folds' if g in lv else 'frozen'} mid={'folds' if g in md else 'frozen'}")
        else: print(f"same    {v}:{g} {'folds' if g in lv else 'frozen'}")
print(f"RESULT differs={odd} of {n}")
