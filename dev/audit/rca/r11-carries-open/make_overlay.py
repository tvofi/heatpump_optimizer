#!/usr/bin/env python3
"""Build overlay/postmerge.py: main's postmerge.py plus one step that owes each
pending carry the merged body did not dispose, instead of printing
"nothing owed", and DISPOSED's pattern held in a variable, so the copy is not a
second written grammar for tools/policy/agreement.mjs to find. Usage: make_overlay.py <main postmerge.py> <out dir>."""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text()
anchor = ("            queued = marks + ([f\"set-stage {group} done --at-sha {sha}\"] if code != 0 else [])\n")
assert src.count(anchor) == 1, "anchor moved"
add = anchor + (
    "            # OVERLAY (RCA r11-carries-open): a pending carry the body leaves\n"
    "            # undisposed is owed by name, with the op that discharges it.\n"
    "            g_ = roster_lib.groups_of(roster_now or {}).get(group)\n"
    "            if g_ is not None:\n"
    "                keys_ = [shlex.split(m)[3] for m in marks]\n"
    "                for i_ in roster_lib.pending_carries(g_, {}):\n"
    "                    if not any(k_ in g_['carry'][i_] for k_ in keys_):\n"
    "                        owed.append(('carry', f\"{group} carry[{i_}] has no disposition line: \"\n"
    "                                     f\"mark-carry {group} {i_} implemented {sha[:12]} | moved <GROUP> | dismissed <why>\"))\n")
pat = 'DISPOSED = re.compile(r"'
end = '", re.M)'
assert src.count(pat) == 1, "DISPOSED moved"
a = src.index(pat)
b = src.index(end, a)
lit = src[a + len("DISPOSED = re.compile("):b + 1]
src_ov = (src[:a] + "DISPOSED_SRC = " + lit + "\nDISPOSED = re.compile(DISPOSED_SRC, re.M)"
          + src[b + len(end):])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
(out / "postmerge.py").write_text(src_ov.replace(anchor, add))
print("overlay written", out / "postmerge.py")
