# State of the live review, R13-STRESS-GUARD
Looked at up to 75133833ceb49e8eefe526025ab5723472bdf314.
- Four blocking findings sent, all settled, 2 to 4 checked again at this head (partial.py, uncovered2.py, fewer.py).
- Two notes sent at 5a72a6300d3, both answered at this head.
- This head adds 8 houses: no kind house_kind can name is missing, and the two said not to be built were not built by any of 144 plants tried (unbuilt.py).
- #5249 checked at both ends with the finder's harness: 36 missed rows at the base, 0 here.
- The fifth blocking finding (heating days left out at 61c318de150) is closed at 75133833ceb by my own run of heat_evals.py.
- Open: one note (the recorded-ratio budget goes red on an unchanged tree on one server).
- Null control 1 at 5a72a6300d3: 154 of 155, the one red is that recorded-ratio budget; every new check quiet, whole sweep 1.026x.
- family_cpu_2x: the base fires no CPU channel for tariff, pv and cycle at 2x; the head names the kind and each scenario for every family, and nothing at 1x.
- shape_2x: zones, valve hold and wood coil sampled 0, 0, 0 at the base and flagged 0; sampled and flagged at the head.
- Left for the frozen head: delta, null control again, pins, closures, added gate seconds, every issue answered, verdict.
