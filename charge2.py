import os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests/hastub"), os.path.join(os.getcwd(), "tests")]
import physics_metamorphic as M
for out in (-10.0, 0.0, 7.0):
    for steps in (1, 2, 4):
        c = M._fixed_charge(out, steps); print(out, steps, {k: round(v, 4) for k, v in c[0].items()}, {k: round(v, 4) for k, v in c[1].items()}, c[2])
