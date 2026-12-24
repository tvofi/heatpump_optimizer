# RESULT: batchd-34115b99-early-1

head=34115b99e8319161fcc80e0cd2da1ce01b2a88ee
target=34115b99e8319161fcc80e0cd2da1ce01b2a88ee
main=40527efbe67f6f8e2782235e4a4db37632ca9e17
tree=fdb9963bca177df8c9faab09a447956c1048979c

structure rc=1 (75 s, logs/000.log)
entities: NOT RUN to its end yet: running for 21 min, last line: ok   --anchor re-drives one site: the real pin is reproduced, a pin planted on a script that does not kill it is reported NOT REPRODUCED after its own run, and 
harness_headers: NOT RUN
typing_ruler: NOT RUN
check_scopes: NOT RUN

    FAIL module_excess_loc 20236 > 20233 (+3)
    ok   name_kept_members 35 <= 35
    ok   seam_cut_total 402 <= 402
    ok   unloaded_package_imports 0 <= 0
    the last lines:
    | ########## ratchet vs structure_budgets.json (recorded_at 5d92b1e54c87) ##########
    |   ok   class_excess_loc 15608 <= 15608
    |   ok   const_modules_over_50 4 <= 4
    |   ok   coordinator_attrs 129 <= 129
    |   ok   coordinator_multiassigned_attrs 96 <= 96
    |   ok   coordinator_private_reach 0 <= 0
    |   ok   dead_class_constants 4 <= 4
    |   ok   dead_methods 0 <= 0
    |   ok   dead_nested_functions 0 <= 0
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 2 <= 2
    |   ok   functions_cc_over_15 24 <= 24
    |   ok   functions_cc_over_25 6 <= 6
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 4 <= 4
    |   ok   inherited_excess_loc 891 <= 891
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 6858 <= 6858
    |   ok   max_method_loc 340 <= 340
    |   ok   methods_over_150 12 <= 12
    |   ok   methods_over_200 6 <= 6
    | FAIL module_excess_loc 20236 > 20233 (+3)
    |   ok   name_kept_members 35 <= 35
    |   ok   seam_cut_total 402 <= 402
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | 1 STRUCTURE BUDGET(S) BREACHED
    | Three responses, all of them deliberate: pay for the lines
    | elsewhere; re-record because the tree genuinely improved; or, for
    | a genuine new production FEATURE, RAISE the budget because the
    | capability is worth the structure it costs. Paying is the first
    | question; a raise is for when the honest answer is that you
    | cannot. A raise needs the repository OWNER'S EXPLICIT CONFIRMATION
    | before the branch is pushed -- stop and ask, do not push and
    | explain.
    | A budget may only be re-recorded deliberately, on a clean tree,
    | with the reason in the COMMIT -- never to make a failure go away.
    | --record refuses any row that moves the wrong way unless you pass
    | --allow-regression="<reason>", and that reason belongs in the commit
    | message: main's history keeps it and never a pull-request body.
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: structure rc=1: FAIL module_excess_loc 20236 > 20233 (+3)
VERDICT: INCOMPLETE
