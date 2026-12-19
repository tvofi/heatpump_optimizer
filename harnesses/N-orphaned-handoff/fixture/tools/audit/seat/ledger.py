"""Null-control fixture ledger: every kind written is tabled, every event has a closer."""
KINDS = {"handoff-no-pr": "derived", "push-stuck": "derived", "reviewer-fire": "event", "postmerge-owed": "event"}
PR_KEYED = ("reviewer-fire",)
ARMS = (("refs/heads/handoff/", "handoff-no-pr"),)
