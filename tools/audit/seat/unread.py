"""A machinery check that cannot read its input prints `unread`, never red (loop-study card L3).

A library, no command: its rules are driven by review_packet.py's and
tests/ci_ratchet.py's self-tests, the two programs that call it.

A check that grades the process (the push-time CI ratchet, or the review
packet's introduced-red read) may be unable to read its input: a cancelled run, a job
still running, a spent API budget, a stale checkout. It then prints one `unread`
line and passes. The third consecutive unread result of the same check on the same key
escalates and fails closed, so an input that stays unreadable is not a silent
pass. A product check keeps failing closed at once: this helper is only for the
process checks that call it.

The count is the caller's. The CI ratchet derives it from its push window (each
newer completed push run graded the same unreadable run once). The review
packet keeps it per pull request in the clone's git directory (`tally`), where
a clean read resets it.
"""
from __future__ import annotations

import json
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
    that cannot be read restarts the count at this result, never above it. One
    that cannot be written escalates at once: a count nobody keeps would read 1
    at every unread result and never reach the third (#5464)."""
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
        return max(n, ESCALATE_AFTER) if unread else n
    return n
