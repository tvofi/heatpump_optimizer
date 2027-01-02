INCOMPLETE

Live review of R13-SYSID-ONE-FIT. No verdict: the head is not frozen. Newest head read: 0042f862fe772b8d4b7620a2df2eb1b77896e7da, base 10023b669a0a167848c2bbae8c1af2efd233edfa.

Findings (FOUND.tsv)
- F1 and F3 are corrected, checked by my own runs. F2 is corrected for wind.
- Open at the newest head, both sent by another reader at 01:26Z and confirmed by my own runs: F6, heavy rain is priced at nothing (-13.0 % adopted with a published +-7.0 %); F5, one breezy night ends the armed experiment and the reason does not name the wind.

Main questions
- The removed fit: dead code in a home, by reading. Every production arm declares a plant, and only an arm without one reached it. Its noise, rank, drift and settle checks never ran there, and the kept fit never had them.
- The kept fit on a drifting sensor (at 2ed691355c): 0.10 K/h was refused in every run; 0.05 K/h with 0.02 K noise was adopted in 2 of 4 nights on two zones, 14 and 16 % low, at weights 0.20 and 0.04. The base runs the same fit, but I did not run this case there.
- Loss in wind and rain, told right, at 2ed691355c: 0.0 % off in the steady and changing skies tried. The base adopted +15 % (one zone) and +12 % (two zones) at 5 m/s.
- The price of F2's correction: with 3, 5 or 8 m/s told right and 0.02 K noise, 16 preset houses finished 9 nights and adopted 3 at the base (2 of them over 10 % off), 8 and 2 at 898ce99426 (none over 10 %), 1 and 0 at 0042f862fe.
- Calm nights at 0042f862fe are identical to the base on the three houses run (one zone with a slab, one zone of radiators, two zones).
- The room: the highest peak I printed at 0042f862fe is 0.65 K against the 0.8 K bound. By reading, the group leaves the ways to stop a run as they were.
- The size on one zone: F1 and F3, both corrected.

Notes, not sent to the builder
- sysid.py:330, `_valve_regulates` takes no weather. Two zones behind a valve at its curve in 8 m/s end with "no step fits within the comfort bound" instead of the valve's own reason (at 898ce99426; the base adopted +21.5 % there).
- Seven mutation-ledger rows name lines that are gone: of_params (2), _finish, identify_slab RETURN_DEL b8b6f28c, _held_equilibrium, _held_state, declared_slab.
- Nothing in sysid.py reads `sensor_drift_prior_c_per_h` or `thermal_mass_prior`; the coordinator still writes the second.
- sysid.py:1842, sysid.py:2297 and README.md:305 still speak of a one-state regression or a fallback.
- sysid.py:818 and 1044 keep a branch for bare temperatures that only tests enter.

Docs: owed. Neither README.md nor docs/ says that the experiment now reads wind and rain, or from which wind a night is refused.

Checks
- At 898ce99426: tests/structure.py, tests/closure.py no-copies and tests/doc_claims.py pass. At 2ed691355c: tests/guard_pins.py passes.
- tests/features_model.py at 898ce99426 was stopped unfinished after 25 minutes, with no result.
- valve_store.py and zone_physics.py come from the merged step-kernel branch and were not reviewed here.

Harnesses on this branch run with HEAD_TREE and BASE_TREE naming the two checkouts.

Left: F5 and F6 at a new head; features, features_model, features_surface and dst_checks; own mutants (none run); the finder's full preset sweep and sysid_bias.py at both ends; sun and an open window; the scoped gate, mutation table and closures at a frozen head.
