"""How far must a valve stand open for a given share of a room's heat? Plain physics, no house. Not production code.
Heat share: one emitter in water of a fixed supply temperature, its heat against the heat at full flow."""
import numpy as np
#: how much of its full flow coefficient the valve passes at position p (textbook shapes, not one maker's data)
CURVES = {"linear": lambda p: p, "quick opening": np.sqrt, "equal percentage, 30": lambda p: np.where(p > 0, 30. ** (p - 1), 0),
          "equal percentage, 50": lambda p: np.where(p > 0, 50. ** (p - 1), 0),
          "ball": lambda p: np.interp(p, np.linspace(0, 1, 11), [0, .01, .04, .09, .16, .26, .38, .54, .74, .92, 1]),
          "eq. percentage 50, first tenth dead": lambda p: np.where(p > .1, 50. ** ((p - .1) / .9 - 1), 0)}
#: water drop at full flow over (supply - room): floor 35/30, radiator 55/45, radiator 45/35, all in a room of 21 C
DROP = (5 / 14, 10 / 34, 10 / 24)


def heat(phi, drop, auth):
    """auth: the valve's share of the circuit's pressure drop when open; 1 makes the valve decide alone, the cautious side."""
    f = np.where(phi > 0, 1 / np.sqrt((1 - auth) + auth / np.maximum(phi, 1e-9) ** 2), 0); ntu = -np.log(1 - drop)
    return np.where(f > 0, f * (1 - np.exp(-ntu / np.maximum(f, 1e-9))) / drop, 0)


p = np.linspace(0, 1, 1001); AT = (.3, .4, .5, .6, .7)
print(f"{'curve':37s}" + "".join(f"{f'{round(100 * q)} %':>7s}" for q in (.2, .3, .4, .5)) + "".join(f"{f'at {round(100 * q)} %':>9s}" for q in AT))
print("(the least position, %, that gives that share of the heat; then the least and most heat, %, at a position: worst and best of three emitters, authority 1 and 0.3)")
for n, c in CURVES.items():
    lo = np.min([heat(c(p), d, 1.) for d in DROP], 0); hi = np.max([heat(c(p), d, .3) for d in DROP], 0)
    print(f"{n:37s}" + "".join(f"{100 * p[np.argmax(lo >= q)]:7.0f}" for q in (.2, .3, .4, .5))
          + "".join(f"{f'{100 * lo[round(1000 * q)]:.0f}-{100 * hi[round(1000 * q)]:.0f}':>9s}" for q in AT))
