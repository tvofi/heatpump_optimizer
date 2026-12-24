Fix review: merge 12d93629de2db8c5a1e348295ec056c450e83476

pending-ci: gate

R12-SEAM-entry-config-F, second review. Read as the difference from beb3f68602, which was blocked: one commit (17dde298c4) and the two merges of main, the last at 29be5a7849. The first review's other results stand; none of its lines changed.

## The blocking finding is cured

`tests/class_ratchet.py`, run by me, exit codes only: 0 at this head and 0 with main b3809bfe1a merged in, a clean merge. The first head read P7 32 over its recorded 31 on a merged tree.

`_bound_leaf` now picks its zone by the smaller offset at the limit's own instant and converts once. At one instant the smaller offset is the earlier wall time, so the bound is the one the `min()` gave. A stated zone is still taken as stated. Read, not measured by me; the body reports 1253964 equal cases and a control that differs. No record is raised.

## The merge of main

One file was resolved by hand, `boost.py`. The room-source store is main's one object per coordinator, with this branch's stated zone and without main's `lead=None`: both sides' intent is kept, since this branch holds the room source's instants to the clock. The six other stores or records that pass `lead` are unchanged.

The `_Reads` docstring now claims the latest load only, as the first review's note asked.

No version, claim, golden or budget file is in the diff against main.

## Notes

- Note: the items not built (D10-s1-01, D10-s1-02, D12-s2-02) are stated in the body and routed by nobody. Carry: dismissed: for the orchestrator to place, as at the first review
- Note: not run by me: `tests/finite_boundary.py`, `tests/features_inputs.py`, `tests/features.py`, `tests/entities.py`, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
