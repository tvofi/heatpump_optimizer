Fix review: merge d1924d8eb4b6d814e2155c8e47f4bb890c9b9993

Scope: delta. What the conflict resolution changed against the patch reviewed at `c541b389b3e5ed98125b78111a1cca2af1615ab9` (verdict: merge), plus that verdict's findings. Base: #4852's head `fa69ae2fb1`, on #4808's head, on a base whose tree is identical to main `6502411cdb`. The head's tree `513c3fb340c7fd71ab97198a1f3133f15169a9ab` is also the tree of `ed8c4c7ad5` and of the batch head `e8b3a1104b`.

## The resolution

- The pull request's own patch is unchanged. Of 51 files, 49 carry the same added and removed lines as the reviewed patch, also in three lines of context, and no file was added or dropped (`ev/patch_compare.txt`, `ev/context_compare.txt`). So nothing of main is undone and nothing rides along, the bot's merge of main included.
- `tests/structure_budgets.json`: recorded numbers only.
- `tests/golden/claimed_drift.txt`: both comment blocks are present whole. Each of the six `coord_*` lines carries #4852's reason and this pull request's, word for word. `direct_flow_carnot` keeps #4852's reason; only a space before the comment changed, which the claim parser strips.

## The merged claims, driven (`ev/drift_judged.txt`)

The reviewer captured the seven claimed fixtures at #4808, #4852 and this head, and judged them with `env_drift.py`'s own functions.

- Against #4852: each `coord_*` fixture moves in exactly the two leaves this pull request names, and `direct_flow_carnot` does not move. 0 unclaimed, and no claim this branch wrote is stale.
- Against #4808, which carries neither claim: four leaves per `coord_*` fixture, two for each reason, and `direct_flow_carnot` moves as #4852 claims. 0 unclaimed.
- Control, `coord_dhw`'s line removed: 1 unclaimed drift, so the line is needed.

The resolution touches no production code, so there is no production mutant to run.

## Measured at this head

- `tests/structure.py`: rc 0, and the re-recorded budget equals its measurement: module_excess_loc 21493. class_excess_loc 16361, max_class_loc 7422 and seam_cut_total 412 hold (`ev/structure.txt`).
- The round-4 register, joined by its merge driver: `claims.py` run again leaves the tree clean (`ev/register.txt`).
- `features_freeze.py --check` holds, `env_drift.py --claims-only` is ok. VERSION, manifest and notes are untouched.
- `git merge-tree` with main `6502411cdb` exits 0.

## Findings

- `docs/configuration.md` still names the duty verdict *unknown* in three places, as the reviewed verdict noted. The resolution does not change it. Note: docs-stale, not blocking. Carry: R12-TEXT-docs-mechanics
- The reviewed verdict's other three findings were dismissed there, and the resolution does not touch the code they concern. Carry: dismissed: ruled on at the reviewed head, unchanged here

## Not run here

The behaviour tests and the 57-scenario golden drift run belong to the full test of the batch tree, which this verdict does not repeat or vouch for.
