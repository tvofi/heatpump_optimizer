#!/usr/bin/env python3
"""Apply the round-12 cut to finder prompts rendered by round 11's render_finder_prompt.mjs.

Usage: python3 -I cut_prompts.py --cut CUT.json --prompts <dir holding one rendered dir per box> [--write]

For every <box>/<dim>-<sN>.md:
  * a seat of a whole-scope dimension (D11 D13 DX0) is left byte-identical;
  * a seat cut.py kept gets one ROUND-12 SCOPE paragraph inserted before "YOUR CELLS." (exactly one
    match, or exit 2: a moved prompt is a refusal, never a silent no-op);
  * a seat cut.py dropped is reported NOT-FIRED and left out of that box's --seats list.
D12 and D16 seats also get a ROUND-12 LEDGER paragraph (cards E12-D12, E12-D16, non-gating) until their briefs merge.
D1's control arm is round 11's twin render (`--twin D1-sN`), left as rendered: full scope, unchanged
brief, ids from 71, report under D1/sN-twin/. Prints, per box, the --seats list finder_box_dispatch.py takes.
Without --write nothing is written (a dry run that still checks every anchor)."""
import argparse, json, sys
from pathlib import Path

ANCHOR = "YOUR CELLS."


LEDGER = {
    "D12": ("generality", "enumerate.py d12-cells --pairs",
            "`<level cell>\\t<source>\\t<script>::<check>`, one row per cell; a pair cell counts only on a run whose "
            "generator is shown to have drawn it"),
    "D16": ("operation", "enumerate.py d16-writes --cells",
            "`<cell>\\t<script>::<check>`, re-cut to the universe that command prints at this baseline; a seed row naming "
            "no item of it is re-keyed or dropped"),
}


def ledger_block(dim):
    """Owner ruling tvofi 2026-12-20 (cards E12-D12, E12-D16 accepted and non-gating): the ledger format rides in
    the prompt until the brief edits merge."""
    term, universe, fmt = LEDGER[dim]
    return (f"ROUND-12 LEDGER (owner ruling tvofi 2026-12-20, card E12-{dim}, until {dim}.md carries it): your report's "
            f"cell ledger is the one `python3 -I tools/audit/product_reads.py {term} --ledger <your ledger> --repo .` reads, "
            f"over the universe `python3 -I tools/audit/{universe}` prints at this baseline. A row is {fmt}. Before you "
            f"report, run that command on your ledger: it must print a RESULT line and exit 0. A REFUSE (exit 2) is a "
            f"ledger to fix, never a finding to report.\n\n")


def block(dim, e, seat):
    files = e["seats"][seat]["files"]
    rule = ("its cells whose file is in the changed set C, or a text file of its universe that names a changed file"
            if e["mode"] == "docs" else
            "its cells whose file is in W, the changed set C widened by every tests/closures.json script whose closure meets C")
    nofile = files == ["<none>"]
    head = (f"ROUND-12 SCOPE (owner ruling tvofi 2026-12-19, round 12 trims its finder scope to the intake sweep's "
            f"delta): this round you measure only the part of the tree that changed since the r12pre intake baseline "
            f"{e['_from']}, up to this round's baseline. ")
    if nofile:
        return head + (f"Your dimension has no file axis, so you run every step you own, and you report a finding only if "
                       f"its owning file is in W: the {e['_widened']} paths listed in dev/audit/rounds/round12/finder-cut/W.txt "
                       f"at this baseline. A finding outside W is out of round 12's scope: name it in your report's "
                       f"non-findings with the reason `outside the round-12 delta`, never as a finding.\n\n")
    return head + (f"Of the cells below, you own only {rule}: these {len(files)} files, and no other. Measure every one of "
                   f"them, all your steps: {json.dumps(files)}. A file of your scope not in this list is out of round 12's "
                   f"scope; a step's enumerator still runs whole, and you report only what lands in these files.\n\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cut", required=True)
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    cut = json.load(open(a.cut))
    rc, fired, dropped = 0, 0, []
    for box in sorted(p for p in Path(a.prompts).iterdir() if p.is_dir() and p.name.startswith("B")):
        keep = []
        for f in sorted(box.glob("D*-s*.md")):
            sid = f.stem
            if sid.endswith("-twin"):
                continue
            dim, _, seat = sid.partition("-")
            e = cut["dimensions"].get(dim)
            if e is None:
                print(f"refuse: {sid} has no dimension in the cut", file=sys.stderr)
                return 2
            if e["mode"] == "whole":
                keep.append(sid)
                continue
            if seat not in e["seats"]:
                dropped.append(f"{box.name}:{sid}")
                continue
            t = f.read_text()
            if t.count(ANCHOR) != 1:
                print(f"refuse: {f} holds '{ANCHOR}' {t.count(ANCHOR)} times, not once", file=sys.stderr)
                rc = 2
                continue
            e2 = dict(e, _from=cut["from"], _widened=cut["widened"])
            t = t.replace(ANCHOR, block(dim, e2, seat) + (ledger_block(dim) if dim in LEDGER else "") + ANCHOR)
            if a.write:
                f.write_text(t)
            keep.append(sid)
        fired += len(keep)
        print(f"BOX {box.name} --seats {','.join(keep) if keep else '(none: do not fire)'}")
    print(f"NOT-FIRED {' '.join(dropped) if dropped else '-'}")
    print(f"RESULT fired={fired} not_fired={len(dropped)} {'written' if a.write else 'dry-run'} rc={rc}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
