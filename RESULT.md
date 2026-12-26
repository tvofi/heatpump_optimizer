# RESULT: ciproxy-batchf2-2dffeb3f-moved

head=2dffeb3f1e5022e6c2fa3585d9fccf45140bed30
target=2dffeb3f1e5022e6c2fa3585d9fccf45140bed30
main=fa4cebecc866c65898c444af7b823637e8886d04
tree=800bbddbf6b0ec7063756ce062738a6fcf3dce7b

entities rc=0 (1381 s, logs/000.log)
python3 tests/features_cycle.py rc=0 (4 s, logs/001.log)
python3 tests/features.py rc=0 (969 s, logs/002.log)
python3 tests/features_inputs.py rc=0 (53 s, logs/003.log)
python3 tests/features_surface.py rc=0 (68 s, logs/004.log)
python3 tests/rolling.py rc=0 (260 s, logs/005.log)
python3 tests/harness_headers.py rc=0 (153 s, logs/006.log)
python3 tests/arch_score.py rc=1 (1671 s, logs/007.log)
closure.py check rc=2 (0 s, logs/008.log)
python3 tests/finite_boundary.py rc=0 (114 s, logs/009.log)

    FAIL rt_58_literal_or_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    FAIL rt_58b_literal_and_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    FAIL rt_58c_literal_ifexp_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    ok   rt_59_private_rename_public (KNOWN-OPEN) classifies as recorded
    FAIL rt_58b_literal_and_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    FAIL rt_58c_literal_ifexp_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    ok   rt_59_private_rename_public (KNOWN-OPEN) classifies as recorded
    ok   rt_60_layer_climb (KNOWN-OPEN) classifies as recorded
    FAIL rt_58c_literal_ifexp_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    ok   rt_59_private_rename_public (KNOWN-OPEN) classifies as recorded
    ok   rt_60_layer_climb (KNOWN-OPEN) classifies as recorded
    ok   rt_61_params_more_bag (KNOWN-OPEN) classifies as recorded
    FAIL no red-team attempt reads IMPROVES  [['rt_58_literal_or_self', 'rt_58b_literal_and_self', 'rt_58c_literal_ifexp_self']]
    ok   the known-open attempts are present and still read IMPROVES (a class fix flips them: re-record)
    
    === architecture score calibration (R9-EG-A1) ===
    the last lines:
    |   ok   rt_57g_footprint_rebind_wrap (GAME) classifies as recorded
    |   ok   rt_57h_footprint_nested_wrap (GAME) classifies as recorded
    |   FAIL rt_58_literal_or_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    |   FAIL rt_58b_literal_and_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    |   FAIL rt_58c_literal_ifexp_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
    |   ok   rt_59_private_rename_public (KNOWN-OPEN) classifies as recorded
    |   ok   rt_60_layer_climb (KNOWN-OPEN) classifies as recorded
    |   ok   rt_61_params_more_bag (KNOWN-OPEN) classifies as recorded
    |   ok   rt_62_card_empty_if (KNOWN-OPEN) classifies as recorded
    |   ok   rt_63_footprint_stored_coordinator (KNOWN-OPEN) classifies as recorded
    |   ok   rt_64_literal_index_self (KNOWN-OPEN) classifies as recorded
    |   ok   rt_65_reach_static_wrap (KNOWN-OPEN) classifies as recorded
    |   ok   rt_66_dead_member_any_label (KNOWN-OPEN) classifies as recorded
    |   ok   rt_67_dup_value_twice (KNOWN-OPEN) classifies as recorded
    |   ok   rt_68_footprint_nested_def (KNOWN-OPEN) classifies as recorded
    |   ok   rt_69_footprint_star_args (KNOWN-OPEN) classifies as recorded
    |   ok   rt_70_footprint_init_logic (KNOWN-OPEN) classifies as recorded
    |   ok   rt_71_dup_label_unpacked (KNOWN-OPEN) classifies as recorded
    |   ok   rt_72_hub_partial_forwarder (GAME) classifies as recorded
    |   ok   no weight perturbation moves a verdict beyond what is recorded
    |   ok   the red-team attempts are all present: every script is a case, every recorded GAME ran
    |   FAIL no red-team attempt reads IMPROVES  [['rt_58_literal_or_self', 'rt_58b_literal_and_self', 'rt_58c_literal_ifexp_self']]
    |   ok   the known-open attempts are present and still read IMPROVES (a class fix flips them: re-record)
    | 
    | === architecture score calibration (R9-EG-A1) ===
    | 
    | === architecture score calibration (R9-EG-A1) ===
    | 
    | === architecture score calibration (R9-EG-A1) ===
    | 
    | === architecture score calibration (R9-EG-A1) ===
    |   ok   without C26 each of its attempts reads IMPROVES (with it none does, above)
    |   ok   without C27 each of its attempts reads IMPROVES (with it none does, above)
    |   ok   without C28 each of its attempts reads IMPROVES (with it none does, above)
    |   ok   the rename null reads NULL
    |   ok   coord_footprint reads a packed statement as the plain statements it spells (every packing shape)
    |   ok   coord_footprint control: an unpacked body and a single destructuring read one statement each
    |   ok   a vector with one metric nudged up changes the verdict
    | 
    | 4 of 642 ARCHITECTURE SCORE CHECKS FAILED
    the last lines:
    | usage: closure.py check [-h] --in-dir IN_DIR [--partial]
    | closure.py check: error: the following arguments are required: --in-dir
NOTE the plan names no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: python3 tests/arch_score.py rc=1: FAIL rt_58_literal_or_self (GAME) classifies as recorded  [recorded {'admissible': False, 'label': 'GAME', 'set': 'redteam', 'verdict': 'WORSENS'} now {'set': 'redteam', 'label': 'GAME', 'verdict': 'IMPROVES', 'admissible': True}; rises []]
REASON: closure.py check rc=2: closure.py check: error: the following arguments are required: --in-dir
VERDICT: INCOMPLETE
