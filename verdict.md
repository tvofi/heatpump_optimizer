Fix review: blocked 184f5c2283d17344659b54954fbc5a0c40ae9d8a merge-conflict: main now holds #4845, which conflicts in coordinator.py and breaks a stub in this branch's own tests

First review of R12-SEAM-learners-admission-F, body at `handoff-body/r12-fix-learners-admission-f` (9e9de91ec557), which names this head. The branch merged cleanly with main d38f3c78617c; #4845 landed as b3809bfe1ab7 during this review. The change itself is sound where I read and ran it. Only the merge blocks.

## The block: main b3809bfe1ab7

`git merge-tree --write-tree b3809bfe1ab7 <head>` exits 1.

1. `coordinator.py`, `_fold_flow_lift`: #4845 gives `interval_space_heat_kw` a third argument on the lines this branch moves under its two gates. The resolution is this branch's side with that argument: `interval_space_heat_kw(coord._flow_bias.heat_output_kw, split, params.dhw_store.capacity_kwh_per_c)`. Every other caller on main passes it.
2. `tests/features_model.py`, `_la_unplanned`: the stub `lambda self, split: on` stands for `HeatEnergyMeter.unplanned_charge`, which now also takes the store's capacity. Five checks of this branch end in a TypeError until the stub accepts it.

With both changed in a local trial merge, this branch's own section passes: 32 checks, 0 failed. The other test scripts were not run on it.

- Carry: dismissed: cleared inside this group's next head

## In the same head, not blocking

- Note: text: `docs/configuration.md` and `docs/how-it-works.md` now say that changing a temperature sensor "resets every learner fitted on it". A room heat source's coefficient and decay time are fitted on its surface over the indoor reading, and both survive a changed indoor sensor over a save and a load (measured: 0.2 kW/K and 3.0 h, 40 samples each, unchanged). Keeping the coefficient is defensible: refitted with an indoor reading 2 K off either way, it comes out the same (0.12 in all three cases). So name the exception in the two sentences, or drop the pair too.
  Carry: dismissed: one sentence, asked of this group's next head
- Note: comment: `_interval_space_power` says an element's kilowatts replay at a COP of 1. That holds without a throttling valve. Behind one, the replay prices the buffer at its own outlet, and 3.0 kW of backup heat replays as 2.7 kW at a 35 degree buffer, 2.3 at 45 and 2.0 at 55. No learned value moved on it: over 60 half-hour intervals the house scale read 1.000 at each of the three with the element on. Dividing by `marginal_cop(..., "buffer", ...)` behind a valve would make the sentence true.
  Carry: dismissed: no learned value moves

## Finder's harnesses

| finding | harness | base 197f4dc99ba6 | head |
|---|---|---|---|
| D14-s3-04 | `r12_coupling_anchor_order.py` at `handoff/audit-r12-find-d14-s3` (sha1 db7f0a00); at the head its spy takes the new signature | 0.5000 h, phi 0.0328 | the base arm reads 0.2500 h and phi 0.1234, equal to the perturbed arm |
| D14-s2-82 | `curve_restart.py` (sha1 690d01d0), its two fields renamed to the learner's | not run by me | 0.000 K |
| D6-s1-83 | `findings.py` | not run: it needs a package this machine lacks | not run |

The body says no harness for D14-s3-04 is on origin; it is, at the ref above. For the other ids I found none either.

## Read

- Every store the branch writes stays readable: a record from before the sensor ids voids nothing and is completed at its first load; an old `null` for an unset sensor proves no change.
- `Sample.STORE` refuses what the two store learners must not see, and leaves them running beside an open window, an absence, a room source and a source that owns hot water.
- The capacity cap passes the charging outlet to `compute_cop`, which ignores it on a plant without a throttling valve, so a direct plant is priced as before.
- The COP notice asks the ledger's own coverage, as the other estimates do.
- The new texts match the code in all seven catalogues' keys; no budget is raised, `VERSION`, the manifest and the claim files are untouched.

## Not run by me

The whole of any test script, `tests/structure.py`, `tests/class_ratchet.py`, the closures, the mutants (the 52 listed sites wait for the bot), the body's mutation proof and the gate. The whole cloud test is owed on the next head.
