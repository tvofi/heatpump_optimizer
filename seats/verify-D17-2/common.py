"""Shared start-up for seat verify-D17-2's own harnesses (not a harness itself).

The entry is set up through the real async_setup_entry by the finder's rig.py (D17/s3); the metrics, houses and
clocks here are this seat's own. Run each v2_*.py from the baseline root:
  PATH=$HOME/venv-ci/bin:$PATH PYTHONPATH=tests/hastub python3 $HOME/verify-D17-2/v2_<name>.py [case ...]
"""
import os, sys  # noqa: E401
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402
from rig import footer  # noqa: F401,E402


def res(k, v, u=""):
    print(f"RESULT {k}={round(v, 3) if isinstance(v, float) else v} {u}", flush=True)


def go(cases):
    for n in [a for a in sys.argv[1:] if a in cases] or list(cases):
        asyncio.run(cases[n]())
    footer()
