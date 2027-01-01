"""D8.M5: does the gate's check "nothing the card addresses is disabled by default (#1335)" see every sensor the card reads?

metric: unseen_reads = default-off sensors the card names by suffix that tests/entities.py's own `_card_ids` does not hold.
run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m5_gate_reads.py [--perturb]
     --perturb: every suffix the card reads is spelled as a full id in the text handed to the gate's parser; unseen_reads -> 0
expected: 6 of 6, exact; perturbed 0. baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux x86_64
hooks: tests/entities.py's `_card_ids` statements, executed from the file's text (never copied).
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import *  # noqa: F401,F403
import m4_defaults as M
src = (ROOT / "tests/entities.py").read_text()
a = src.index("_card_ids = {\n    eid.strip"); b = src.index("_card_disabled = sorted(", a)
off = {e.entity_id for _, e in M.house({}, {}) if not enabled(e)}
reads = {f"sensor.heat_pump_optimizer_{k}" for k in M.READS} & off
text = M.CARD + ("\n" + "\n".join(f'"{i}"' for i in reads) if "--perturb" in sys.argv else "")
ns = {"re": re, "_card_text": text}
exec(compile(src[a:b], "tests/entities.py:_card_ids", "exec"), ns)
print("read by the card, off by default, unseen by the gate:", sorted(reads - ns["_card_ids"]))
print(f"RESULT card_reads_default_off={len(reads)} count")
print(f"RESULT unseen_reads={len(reads - ns['_card_ids'])} count")
footer()
