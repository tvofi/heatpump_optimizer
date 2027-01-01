"""D14-s1: the five GitHub-read classes, re-counted from the committed slice of r12_d14_gh_inputs.py's output.
Metric: reddened = measured merges of main into a branch with a check that fails at the merge and did not fail at parent 1;
  reddened_non_main = those with such a check that did not also fail on main; same_head_repeats = verdict comments after the
  first at one head and one patch-id; blocked = blocked verdicts; stranded = handoff topics with a body, no PR, not on main.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/gh_rows.py [--perturb]
Slice: r12_d14_gh_inputs.py --since 2026-12-17T00:00:00Z --until 2026-12-31T19:15:35Z --only N-postreview-merge-red (merges);
  the box's own reading from 2026-12-30T00:00:00Z for the other four. Only the 21 of 345 merges with check runs at both
  ends can be compared, so the count is a floor and no rate is claimed.
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: reddened=8, reddened_non_main=7, same_head_repeats=7, blocked=0, stranded=1 (exact).
Hooked: dev/audit/harnesses/r12_d14_gh_inputs.py rows. Perturbation: each merge read with its parent 1's failures (a merge
  graded before it is published) -> reddened to 0. Machine: box B7. Counts only.
"""
import hdr, sys, json, os
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gh_slice.json"))); P = "--perturb" in sys.argv
red = nm = 0
for i in d["merge_red"]["items"]:
    fails = i["parent1_failures"] if P else i["merge_failures"]
    key = lambda x: x if isinstance(x, str) else x.get("name")
    new = ({key(x) for x in fails} - {key(x) for x in i["parent1_failures"]}) & {key(x) for x in i["reddened_by_merge"]}  # a check that never ran at parent 1 proves nothing
    non = new & {key(x) for x in i["reddened_non_main"]}
    red += bool(new); nm += bool(non)
    if new: print("SEAM merge", i["merge_sha"][:10], sorted(new), "non_main", sorted(non))
rep = 0
for i in d["rebuy_items"]:
    seen = set()
    for t, h, vid, pid, src in i["verdicts"]:
        if (h, pid) in seen: rep += 1; print("SEAM repeat", i["pr"], t, vid)
        seen.add((h, pid))
print(f"RESULT measured_merges={len(d['merge_red']['items'])} merges"); print(f"RESULT reddened={red} merges"); print(f"RESULT reddened_non_main={nm} merges")
print(f"RESULT same_head_repeats={rep} verdicts"); print(f"RESULT blocked={sum(k=='blocked' for k in d['gate_kinds'])} verdicts of {len(d['gate_kinds'])}")
print(f"RESULT p2b_name_mismatch={sum(i['mismatch'] for i in d['p2b'])} runs"); print(f"RESULT stranded={sum(i['orphaned'] for i in d['orphans'])} topics of {len(d['orphans'])}"); hdr.tail()
