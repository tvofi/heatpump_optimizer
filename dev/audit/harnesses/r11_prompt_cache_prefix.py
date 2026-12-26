#!/usr/bin/env python3
"""R11-PROMPT-CACHE: the shared-prefix length, in bytes, of two rendered seats of one role.

    python3 -I dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>

Loads <checkout>/tools/audit/seat/cloud_dispatch.py (any revision: it calls `render`
alone). It renders two reviewers and two fixers whose every seat input differs (repo,
PR, head, nonce, topic, brief, model, environment). Each is rendered as the whole prompt (the flag
path's event) and as the published stub (the event a fired seat opens with). A prompt
cache prefix is shared only while the request text is byte-identical from its start,
so the figure is the count of leading UTF-8 bytes the two events share.

The null control is printed beside every pair: the same seat rendered twice shares its
whole length, so a measurement that could not tell two seats apart would print a
`shared` equal to `whole`.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

HEADS = ("0123456789abcdef" * 2 + "01234567", "fedcba9876543210" * 2 + "fedcba98")
SEATS = (dict(env_id="env_x", model="opus", repo="owner/name", pr="7", topic="t-1", nonce="abc123" * 4,
              brief="One.\n"),
         dict(env_id="env_y", model="sonnet", repo="other/repo", pr="81", topic="u-2", nonce="def456" * 4,
              brief="Two, longer.\n"))


def load(tree: Path):
    path = tree / "tools/audit/seat/cloud_dispatch.py"
    spec = importlib.util.spec_from_file_location("cloud_dispatch_measured", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def shared(x: bytes, y: bytes) -> int:
    return next((i for i, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))


def event(cd, role: str, head: str, seat: dict, stub: bool) -> bytes:
    kw = dict(seat)
    if role == "fixer":
        kw["pr"], kw["nonce"] = "", ""
    if stub:
        kw.update(publish_ref=f"dispatch/{role}-{kw['topic']}", pin=head)
    return cd.render(role, head, **kw)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"].encode()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree", required=True, type=Path)
    cd = load(ap.parse_args(argv).tree.resolve())
    for role in ("reviewer", "fixer"):
        for stub in (False, True):
            a, b = (event(cd, role, h, s, stub) for h, s in zip(HEADS, SEATS))
            same = event(cd, role, HEADS[0], SEATS[0], stub)
            print(f"{role:8} {'stub ' if stub else 'whole'} shared={shared(a, b):5d} "
                  f"lens={len(a)},{len(b)} null(same seat twice): shared={shared(a, same)} whole={len(a)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
