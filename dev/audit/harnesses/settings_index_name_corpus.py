#!/usr/bin/env python3
"""The entry-name domain of ``settings_index.index``'s read-back (#4256 review).

``diagnostics.redacted``'s value pass rewrites a mapping's keys as well as its
values, so an entry name that is part of a key renames that key. ``index``
once read each value back by its key and raised ``KeyError`` on both new
options pages (Find a setting, All settings as text).

THE CORPUS, generated from the tree under test rather than listed. It holds every
option key ``index`` returns for the test suite's base install, every
six-character window of those keys (``replay_doc.LEAK_MIN_CHARS``: a shorter
private value is not searched for), and the payload's own key ``settings``.
Each is set as the entry name; both steps are opened and the index re-read.
A name counts as raised or misread when either step raises or the index's
key set differs from the base install's.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/settings_index_name_corpus.py

It measures the checkout it is run from (the suite's path setup is relative
to the working directory); for the control, run this file from another
worktree: the PR's pre-fix head raises on every name of its corpus.
"""
from __future__ import annotations

import asyncio
import pathlib
import sys

ROOT = pathlib.Path.cwd()
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/hastub"), str(ROOT)]
# The suite's own install builders, without running its checks.
_SOURCE = (ROOT / "tests/config_flow_steps.py").read_text().rsplit("sys.exit(asyncio.run(main()))", 1)[0]
SUITE: dict = {"__name__": "config_flow_steps_harness", "__file__": str(ROOT / "tests/config_flow_steps.py")}
exec(compile(_SOURCE, str(ROOT / "tests/config_flow_steps.py"), "exec"), SUITE)
WINDOW = 6  # replay_doc.LEAK_MIN_CHARS


def corpus(keys: set[str]) -> list[str]:
    windows = {key[i:i + WINDOW] for key in keys for i in range(len(key) - WINDOW + 1)}
    return sorted(name for name in keys | windows | {"settings"} if len(name) >= WINDOW)


async def measure() -> tuple[int, dict[str, str]]:
    plain = {s.key for s in SUITE["index_of"](SUITE["fresh_options"]()[0])}
    names = corpus(plain)
    bad: dict[str, str] = {}
    for name in names:
        flow, entry, _hass = SUITE["fresh_options"]()
        entry.data = {**entry.data, "name": name}
        try:
            await flow.async_step_all_settings(None)
            await flow.async_step_find_setting(None)
            if {s.key for s in SUITE["index_of"](flow)} != plain:
                bad[name] = "index keys differ"
        except Exception as err:  # noqa: BLE001 -- every failure is the measurement
            bad[name] = repr(err)
    return len(names), bad


if __name__ == "__main__":
    size, bad = asyncio.run(measure())
    for name, why in list(bad.items())[:5]:
        print(f"  {name!r}: {why}")
    print(f"RESULT names={size}")
    print(f"RESULT raised_or_misread={len(bad)}")
    sys.exit(1 if bad else 0)
