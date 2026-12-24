"""D4-k2-B2 harness: field help whose translation drops the numeric anchors English gives (F4).

Measures: over every flow field help text (``<flow>.step.<step>[.sections.<s>]
.data_description.<field>`` in strings.json) x every non-English catalogue
(translations/{da,de,fi,nb,sv}.json), the cells where a number the English
help states (any digit run, decimal comma normalised to a point) is absent from
the translated help. The translated help is the text Home Assistant shows a
user whose language is that catalogue's; a number dropped from it is a
reference value that user does not get.

Count's key: the catalogue text the frontend resolves for that field in that
language (the same path lookup ``tests/entities.py:_frontend_flow_text`` uses),
compared as a multiset of numbers with the English source. Numbers spelled as
clock times ("13:00" vs "kl. 13") are compared on the hour only.

Instrumented symbol: the catalogues are the production artefact read by Home
Assistant's translation loader (custom_components/heatpump_optimizer/
translations/*.json); the field universe is every data_description key the
catalogue carries for config and options steps (536 fields at baseline).

Run (from the repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/B/f4_help_anchors.py
  ... --list      prints the universe (field x language), one cell per line

Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674:
  RESULT help_cells=2680 cells, RESULT help_anchor_loss=5 cells (+-0)
Machine: shared Linux sandbox (counts only; contention-immune).
"""
import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import json
import pathlib
import re
import sys
import time
from collections import Counter

_t0_cpu, _t0_wall = time.process_time(), time.perf_counter()
PKG = pathlib.Path("custom_components/heatpump_optimizer")
LANGS = ("da", "de", "fi", "nb", "sv")


def _fields(cat):
    for flow in ("config", "options"):
        for sid, st in ((cat.get(flow) or {}).get("step") or {}).items():
            for k, v in (st.get("data_description") or {}).items():
                yield f"{flow}.step.{sid}.data_description.{k}", v
            for sec, sv in (st.get("sections") or {}).items():
                for k, v in (sv.get("data_description") or {}).items():
                    yield f"{flow}.step.{sid}.sections.{sec}.data_description.{k}", v


def _numbers(text):
    text = re.sub(r"(\d{1,2}):\d{2}", r"\1", text)  # clock time -> hour
    return Counter(n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", text))


def main():
    src = dict(_fields(json.loads((PKG / "strings.json").read_text(encoding="utf-8"))))
    cells, loss = [], []
    for lang in LANGS:
        tr = dict(_fields(json.loads((PKG / "translations" / f"{lang}.json").read_text(encoding="utf-8"))))
        for path, en in src.items():
            cells.append(f"{lang}.json:{path}")
            missing = _numbers(en) - _numbers(tr.get(path, ""))
            if missing:
                loss.append((lang, path, sorted(missing), en, tr.get(path, "")))
    if "--list" in sys.argv:
        print("\n".join(cells))
        return
    for lang, path, miss, en, t in loss:
        print(f"LOSS {lang}.json:{path} missing={miss}\n   en: {en[:120]}\n   {lang}: {t[:120]}")
    for lang in LANGS:
        print(f"RESULT help_anchor_loss[{lang}.json]={sum(1 for x in loss if x[0] == lang)} cells")
    en = dict(_fields(json.loads((PKG / "translations" / "en.json").read_text(encoding="utf-8"))))
    null = sum(1 for path, t in src.items() if _numbers(t) - _numbers(en.get(path, "")))
    print(f"RESULT null_control_en_loss={null} cells (en.json against strings.json; must be 0)")
    print(f"RESULT help_fields={len(src)} fields")
    print(f"RESULT help_cells={len(cells)} cells")
    print(f"RESULT help_anchor_loss={len(loss)} cells")
    print(f"RESULT help_anchor_loss_fields={len({x[1] for x in loss})} fields")
    cpu, wall = time.process_time() - _t0_cpu, time.perf_counter() - _t0_wall
    print(f"RESULT thread_factor={cpu / wall if wall else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        swap = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin "))
    except (OSError, StopIteration):
        swap = -1
    print(f"RESULT swapins={swap}")


if __name__ == "__main__":
    main()
