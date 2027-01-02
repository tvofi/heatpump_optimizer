INCOMPLETE
R13-MESSAGE-PATH, live review; heads read: b5d3054f28, d50c0923bb, f11caab3fb, 0a45ec7175, against the design da1a06c1d6 and its carries.
Findings are in FOUND.tsv, each with its probe beside it. The simulated ones run from the root of a checkout:
PYTHONPATH=tests:tests/hastub python3 <probe>.py (home.py: a home over the real notifier, registry and blueprint branches, on a clock).
core_*.py run the whole integration in a real Home Assistant core with the shipped blueprint: python3 core_live.py night1 <empty dir> <port>.
