Fix review: merge a984a235195c2c1af6ad405b2321af814db8aefd
Seat: 5ddee6191f4c
Merge after one join with main 463533c559bf. The join commit comes back as a delta: its conflict, and the gate run again.

## The two repairs
- enumerate.py --self-test: 184 arms pass. The payment: with the return taken out of `publish` or `publish_config`, typing_ruler.py goes red, each one.
- My own harness, the merge before the payment (8d44b5c57b) against the head: one zone; one zone with a tank; two zones with a written valve; the same with tank and heat-curve topic. 8 cycles each: a failed solve, a target written inside a solve, a reload in the middle, a heat-curve message, comfort reset, mode off and back; the solver's clock stands still. Commands, stores, published data and context: 0 differences in about 25000 values a house, the valve houses included.
- It can see a fault: each of the 8 stores dropped in turn. 7 show in the tank house, the eighth (peak guard) in a direct call; before and head agree there.

## The three rows over main
- coordinator_module_reach 9 to 10: RAISE. No sound payment left. I tried one: read `_learned` once in `CoordinatorDiagnostics.of`. It gives 8 and 7 lines fewer, but entities.py refuses it, rightly: nobody outside holds the whole learner object. Handing `solve_failures` in beside `mode` gives 9 and only moves the read.
- coordinator_multiassigned_attrs 70 to 74: RAISE. _energy_totals, _external_heat, _sysid, _thermal_model each have a real second writer; none is cheap to join.
- archscore.coordinator_private_reach 2 to 18: RAISE. 16 reads of public views; a local name or a hidden view only respells them.

## The conflict: one place, `_apply_comfort_weight`
Main reads the weight by `weight_in_force` and drops `_comfort_weight`; the branch stores the returned context. Keep both: `ctx = _ctx_of(self)`, then `self._ctx = ctx.publish_config(comfort_weight=self._comfort_learner.weight_in_force(ctx._config.comfort_learning_enabled))`. `_comfort_weight` stays deleted; main adds no other caller of the old form. Tried: structure.py passes (10, 74, seam_cut_total 302), features_cycle and typing_ruler rc 0, one-zone and valve house equal to main in every value.

## Whole at the head
entities.py rc 1, 1 of 3535 failed (template arm, main's known D16.md); features.py rc 0, 6456; features_surface.py rc 0, 1482; doc_claims.py rc 0, 493; structure.py rc 0, PASSED. entities.py on the tree joined with 463533c559bf: 3529 of 3529. Main is now 8e8e37da24 (#5823): the same one conflict, coordinator.py untouched by it.

## Notes
1. The body's raise section would be refused at the merge: it has no `Payments tried:` line, and the gate, with main's scorer, reads dS +0.0014, not +1.0014. Its table says const_modules_over_50 is 5 here; it is 4. Carry: R13-MEASURES-HONEST
2. tests/structure.py, `module_reach_sites`: "CoordinatorContext publishes onto the coordinator" is no longer so. Carry: R13-MEASURES-HONEST
Docs: none: no value, text or entity a user sees changes | none | none
