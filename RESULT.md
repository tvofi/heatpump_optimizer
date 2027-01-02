Fix done: a984a235195c2c1af6ad405b2321af814db8aefd

## Not met
- entities.py: 1 of 3535 fails (template arm): main 496db1b2b42b itself fails policy_lint on dev/governance/dimensions/D16.md, about 1531 tokens over cap 1523; this diff does not touch it. Carry: dismissed: inherited from main, a point for the lead
- origin/main moved on to 463533c559 during the run; a trial merge conflicts in coordinator.py. Only 496db1b2b42b is merged, as the brief names; the next merge needs the gate again. Carry: R13-MEASURES-HONEST

## Findings of the delta review
- harness block (enumerate.py --self-test red): fixed, 184 arms pass (before: refused at the first d1-inputs arm). Carry: dismissed: fixed here
- payment (publish returns the context, 8 call sites store it; 14 test sites and r10_cop_gate_slab.py follow): coordinator_module_reach 16 -> 10, coord_footprint 2070 -> 2068. Carry: dismissed: paid here

## Rows (structure / ci budgets)
- coordinator_module_reach 10 (main 9), multiassigned_attrs 74 (main 70), archscore.coordinator_private_reach 18 (main 2): mandate 8291310856, named in the body's Raise justification.
- seam_cut_total 305: the branch had 300, main's record is 305, so no raise over main. Carry: dismissed: equals main's record
- Score: dS +1.0014 IMPROVES (dead_members 1 -> 0, coord_footprint 2070 -> 2068).

## Proof
- Null control: three houses (1 zone, 1 zone with tank, 2 zones with tank), 16 cycles each, reload, one planted failed solve, target / comfort weight / ECL110 writes: commands, stores, published data and context byte-equal to the tree before the payment, solve_time_ms aside. The valve house of the review was not repeated. Carry: dismissed: three houses cover the change
- Gate GATE_SCOPE=auto at 84d2648479: 40 scripts, only entities.py red. At the last head (two ledger files later): entities.py same one check; doc_claims.py rc 0; mutation_table --scope changed --max 0 passed (2 new sites recorded killed).
- Round-evidence harness dev/audit/rounds/round11/D2/s1/switch_back_slab.py keeps the old publish signature and no longer runs on this tree. Carry: dismissed: frozen round evidence
- prepr.sh and a PR were not run or opened; the body lint was not read here. Carry: dismissed: brief asks neither
