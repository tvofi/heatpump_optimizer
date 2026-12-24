"""Plant one fault at a time in tariff.py and ask the new pin."""
import sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import guard_pins as g
T = g.tariff_mod
src = open(T.__file__).read()
F = {
    "unchanged": ("", ""),
    "an end taken unread": ("np.where(surplus(below) > 2e-6, below, -np.inf)", "below"),
    "the upper end's test turned off": ("surplus(above) < -2e-6", "surplus(above) < 2e6"),
    "equal rows read again": ("own = np.any(x != x[0], axis=1)", "own = np.ones(len(x), bool)"),
    "near rows taken as equal": ("own = np.any(x != x[0], axis=1)", "own = np.any(np.abs(x - x[0]) > 1e-3, axis=1)"),
    "no lower bracket": ("if (mid <= below).all():", "if False:"),
    "no upper bracket": ("elif (mid >= above).all():", "elif False:"),
    "any row for all": ("if (mid <= below).all():", "if (mid <= below).any():"),
    "stop read after the frozen rows": ("done = done | (np.abs(count) < 1e-6)", "done = np.abs(count) < 1e-6"),
}
for n, (a, b) in F.items():
    if a and src.count(a) != 1:
        print(n, "-> not planted", src.count(a)); continue
    exec(compile(src.replace(a, b) if a else src, T.__file__, "exec"), vars(T))
    try:
        r = g._mts_pin_bisection_reads()
    except Exception as e:
        r = repr(e)[:60]
    print(n, "->", r, flush=True)
