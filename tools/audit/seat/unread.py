#!/usr/bin/env python3
"""A machinery check that cannot read its input prints `unread`, never red (loop-study card L3).

    unread.py --self-test

A check that grades the process (the push-time CI ratchet, the review packet's
introduced-red read) and cannot read its input -- a cancelled run, a job still
running, a spent API budget, a stale checkout -- prints one `unread` line and
passes; the third consecutive unread result of the same check on the same key
escalates and fails closed, so an input that stays unreadable is not a silent
pass. A product check keeps failing closed at once: this helper is only for the
process checks that call it.

The count is the caller's: the CI ratchet derives it from its push window (each
newer completed push run graded the same unreadable run once), and the review
packet keeps it per pull request in the clone's git directory (`tally`), where
a clean read resets it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ESCALATE_AFTER = 3   # consecutive unread results of one check on one key


def escalated(count: int) -> bool:
    """Whether the <count>-th consecutive unread result escalates."""
    return count >= ESCALATE_AFTER


def line(check: str, why: str, count: int) -> str:
    """The one line a check prints for its <count>-th consecutive unread result."""
    if escalated(count):
        return (f"{check}: unread {count} consecutive times, escalated (fail closed): {why}")
    return (f"{check}: unread ({count} of {ESCALATE_AFTER} before escalation; "
            f"not red): {why}")


def tally(state: Path, key: str, unread: bool) -> int:
    """The consecutive unread count of <key> after this result, kept in the JSON
    file <state>: an unread result adds one, a read resets it to 0. A state file
    that cannot be read restarts the count at this result, never above it."""
    try:
        counts = json.loads(state.read_text())
        counts = counts if isinstance(counts, dict) else {}
    except (OSError, ValueError):
        counts = {}
    n = int(counts.get(key, 0)) + 1 if unread else 0
    counts[key] = n
    if not n:
        counts.pop(key)
    try:
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps(counts, sort_keys=True) + "\n")
    except OSError:
        pass
    return n


def _self_test() -> int:
    import tempfile
    fails = []

    def check(name: str, cond: bool) -> None:
        print(("ok   " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    check("the first and second unread results pass, the third escalates",
          [escalated(n) for n in (1, 2, 3, 4)] == [False, False, True, True])
    check("an unread line says unread and not red below the escalation",
          "unread (2 of 3" in line("c", "why", 2) and "not red" in line("c", "why", 2))
    check("the escalated line says fail closed",
          "escalated (fail closed): why" in line("c", "why", 3))
    with tempfile.TemporaryDirectory() as d:
        st = Path(d) / "sub" / "unread.json"
        got = [tally(st, "k", True), tally(st, "k", True), tally(st, "other", True),
               tally(st, "k", True), tally(st, "k", False), tally(st, "k", True)]
        check("tally counts one key's consecutive unread results; a read resets it; keys are apart",
              got == [1, 2, 1, 3, 0, 1])
        st.write_text("not json")
        check("an unreadable state file restarts the count at this result", tally(st, "k", True) == 1)
    print(f"unread self-test: {'FAILED ' + str(len(fails)) if fails else 'all passed'}")
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        raise SystemExit(_self_test())
    print(__doc__)
    raise SystemExit(2)
