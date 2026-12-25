VERDICT: FAIL
head=66f87cfed2132e7a22e5eb67ac97433572ef3cfe
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=d591570f47cb50583b579cc92b572aff9096327b
job=1 of 3 (checks)

## Commands
config_flow_steps rc=0 seconds=33
guard_pins rc=0 seconds=9
doc_claims rc=0 seconds=324
structure rc=2 seconds=151
typing_ruler rc=0 seconds=19
class_ratchet rc=0 seconds=93
golden rc=0 seconds=280
plan_view rc=0 seconds=2
card rc=0 seconds=180

## FAIL lines (3 after) and last 40 lines of failing logs
== structure rc=2
  last 40 lines:
    |   ok   dead_nested_functions 0 <= 0 [landed at 4c8394524d74, not re-recorded since; the table says 0]
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 1 <= 1
    |   ok   functions_cc_over_15 24 <= 24
    |   ok   functions_cc_over_25 6 <= 6
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 2 <= 2
    |   gain inherited_excess_loc 768 (budget 810, -42; not yet recorded -- see below) [landed at 4c8394524d74, not re-recorded since; the table says 766]
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 6823 <= 6823
    |   ok   max_method_loc 340 <= 340
    |   ok   methods_over_150 12 <= 12
    |   ok   methods_over_200 6 <= 6
    |   gain module_excess_loc 20076 (budget 20078, -2; not yet recorded -- see below)
    |   ok   name_kept_members 35 <= 35
    |   ok   seam_cut_total 402 <= 402
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 2 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   inherited_excess_loc                      810          768        -42  BETTER (lower is better)
    |   module_excess_loc                       20078        20076         -2  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   Run this, and commit the result with this change:
    | 
    |       python3 tests/structure.py --record
    | 
    |   Then say in the COMMIT message which rows moved and why -- the
    |   history of main keeps a commit message, never a PR body.
    | 
    | 2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
    | Nothing here is a violation. Run the command above, commit the
    | table with this change, and say in the commit which rows moved.

VERDICT: FAIL
