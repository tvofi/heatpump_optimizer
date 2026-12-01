Reviewed head: 58c20e89d3a6e3977105df097120fab3e88efa63 (delta over 6c4a0c703bdce78f7d121c1e11b3b1c91a749a5b)
freeze_reviewed_head_copies.txt: features_freeze.py --check copy: lines at 6c4a0c70 (50; 22 are _dsp_/_DSP_/_spread_prices)
features_surface_dsp_block_deleted.out: tests/features_surface.py at the head with lines 682-684 and 701-847 deleted (every _sf_/_SF_ binding): ALL 125 FEATURE CHECKS (surface) PASSED; features_freeze --check on that tree: HOLDS (0 refusal(s))
Plant at head: appending _SF_CP_T0 and _sf_cp_cfg (identical bodies to plants.py's _CP_T0/_cp_cfg, renamed) drew no copy: refusal; appending _CP_T0 under its own name drew one.
