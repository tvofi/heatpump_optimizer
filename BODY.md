RV-D3 verifier, round 11 schema re-intake, main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692
V2 gate: mutant_run.py --in-place, full gate GATE_SCOPE=full GOLDEN_MODE=drift GOLDEN_REF=main^1 (8a9c9a5e); NULL SURVIVED (rc=0, 3078 s). Walls provisional, load1 ~1.1.
D3-s1-52 reproduced verify low -- card_drift moved 0/50 under payloads from two different production trees, card arm 49; closure union still schedules it on 11/11 cell diffs
D3-s1-62 reproduced verify low -- SURVIVED full gate; spec_problem('0.5') invalid -> None
D3-s1-63 reproduced verify low -- SURVIVED; max_abs_component tie label fixed -> rules (3/3 ties)
D3-s1-64 reproduced verify low -- SURVIVED under a green null (settles RED-AS-NULL); min_component tie label
D3-s1-65 fixed-at-main verify low -- KILLED by tests/features.py:769 (#3755 pin, after baseline); probe still 3.638 -> 4.689 K
D3-s1-66 fixed-at-main verify low -- KILLED by the same features.py:769 pin; probe 3.0 -> 3.667 K
D3-s1-67 reproduced verify low -- SURVIVED; holiday DHW windows None -> [] (4/4 unset forms)
D3-s1-68 fixed-at-main verify low -- KILLED in stage 1 by tests/guard_pins.py:1238,:1261 (after baseline); probe 0.2784 -> 2.8 kW (signature-adapted at main)
D3-s1-69 reproduced weaken low -- SURVIVED, but moves only at a per-kWh price of ~1e5 (realistic, negative, 4500 ore-scale: 0 moved); equivalent over the reachable domain
D3-s1-70 fixed-at-main verify low -- KILLED in stage 1 by tests/guard_pins.py:3709 (6a370cbdcc, after baseline)
D3-s1-71 fixed-at-main verify low -- guard moved to _usable_day (price_model.py:168); KILLED by tests/features.py:48642 (a91e824c07); ledger pins it (fc735ea9)
RETURNED c0834b012ce5636a0eccf3ed4fe0b297bd4aad26 refs/heads/handoff/audit-r11-reverify-D3
