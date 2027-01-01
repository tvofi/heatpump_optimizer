# State of the live review, R13-STRESS-GUARD
Looked at up to ff15f9991a27fdd09d5d42f2fe61147e627f3e1e.
- Four blocking findings sent, all settled, 2 to 4 checked again at this head (partial.py, uncovered2.py, fewer.py).
- Two notes sent at 5a72a6300d3, both answered at this head.
- This head adds 8 houses: no kind house_kind can name is missing, and the two said not to be built were not built by any of 144 plants tried (unbuilt.py).
- #5249 checked at both ends with the finder's harness: 36 missed rows at the base, 0 here.
- Running on one server at 5a72a6300d3, base and head: the full sweep against a twin commit, twice; family_cpu_2x_kinds.py; shape_2x.py with and without --add. They start when the server's load allows.
- Left for the frozen head: delta, pins, closures, added gate seconds, every issue answered, verdict.
