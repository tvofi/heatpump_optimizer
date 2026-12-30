INCOMPLETE (findings first; the test repairs are being written)

# patch-brc-dead-tests: head 820242c65bb0, base a5b4956115a9

## Findings on the product

**F1. A zone with both a radiator and a floor circuit gets a wrong valve curve: the house settles up to 4.5 K too warm.**
`valve_store._straight_flows` weighs each zone through `zone_conductances`, one figure a zone, and puts the whole of it in series with the slab.
The radiator circuit does not pass through the slab, so its conductance is understated and the curve is too hot. The base (`_held_flow`) took each circuit alone.
Oracle: the engine itself, tank held hot, constant weather, curve asked for 21.0 C, 600 h.

| house (valve, one tank) | outdoor | base settles | head settles | base flow | head flow |
|---|---|---|---|---|---|
| one zone, radiator + floor | -15 | 21.00 | 25.48 | 26.54 | 31.75 |
| one zone, radiator + floor | -5 | 21.00 | 24.16 | 24.91 | 28.59 |
| two zones, both radiator + floor | -15 | 21.00 | 24.01 | 28.01 | 31.63 |
| two zones, floor / radiator + floor | -15 | 21.00 | 22.87 | 29.31 | 31.63 |

Null control: every house with one circuit a zone settles at 21.00 on both trees, with equal flows.

**F2. In the layout with the slab fed around the valve, a bent (learned) radiator curve is ignored.**
`nzone_flow_set` skips `_bent_flows` when `slab_fed_direct` is set. Two radiator zones, evidence 1.0: base settles at 21.00 / 21.00, head at 21.50 (-15 C) and 20.28 (-5 C).
Null control: the same house in the one-tank layout settles at 21.00 on both trees.

**F3. Ten check functions of tests/guard_pins.py were disconnected, so the script reads green over them.**
`_r12_batch_e_{el_windows,el_io_diag,tighten_a,tighten_c,tighten_d,valve,tail,v5_part_a,v5_b,v6}_pins` all run on the base; on the head `main()` reaches none of them, and six of the ten raise when called.
