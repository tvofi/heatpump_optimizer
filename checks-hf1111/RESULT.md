VERDICT: INCOMPLETE (stopped)
head=029d31f42abf533b9e386fbc9485aee5531f3cd5
target=638ef80fdb1f990188cb8d0341f410251e81b5bf
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=8e0e8c833a18fb8052a27871741860fc63371cf7
planned:
structure rc=1 seconds=230
mutation_table rc=1 seconds=6
closures_no_copies rc=0 seconds=13
class_ratchet NOT RUN
doc_claims NOT RUN
harness_headers NOT RUN
arch_score_head NOT RUN
env_drift_all NOT RUN

## structure rc=1
    | FAIL coordinator_multiassigned_attrs 97 > 96 (+1)
    | FAIL coordinator_private_reach 3 > 0 (+3)
    |   ok   dead_class_constants 4 <= 4 [landed at 4c8394524d74, not re-recorded since; the table says 4]
    |   ok   dead_methods 0 <= 0
    |   ok   dead_nested_functions 0 <= 0 [landed at 4c8394524d74, not re-recorded since; the table says 0]
    | last 40 lines:
    |   ok   methods_over_200 6 <= 6
    |   gain module_excess_loc 20235 (budget 20242, -7; not yet recorded -- see below)
    |   ok   name_kept_members 35 <= 35
    |   gain seam_cut_total 402 (budget 404, -2; not yet recorded -- see below)
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 5 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   class_excess_loc                        15622        15615         -7  BETTER (lower is better)
    |   max_class_loc                            6860         6853         -7  BETTER (lower is better)
    |   methods_over_150                           12           11         -1  BETTER (lower is better)
    |   module_excess_loc                       20242        20235         -7  BETTER (lower is better)
    |   seam_cut_total                            404          402         -2  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   A budget is also BREACHED above, so --record would refuse this table
    |   (#370). Settle the breach first: pay for the lines, or re-record the
    |   whole table with --allow-regression="<reason>" and put that reason in
    |   the commit message.
    | 
    | 2 STRUCTURE BUDGET(S) BREACHED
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

## mutation_table rc=1
    | last 40 lines:
    | MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
    |     - custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_first_refresh_light RETURN_DEL dc31f670: disposition names no site the inventory generates (old pin '            return solve_gate.mark_first_solve_pending(self._build_data_dict(), self.update_interval)')
    |     - custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_run_optimization BOOLOP 54b76512: disposition names no site the inventory generates (old pin '                if rerun and not solve_gate.mode_superseded(solve_gate.gate_for(self), self._mode):')
    |     - custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_run_optimization GUARD_OFF 54b76512: disposition names no site the inventory generates (old pin '                if rerun and not solve_gate.mode_superseded(solve_gate.gate_for(self), self._mode):')
    |     - custom_components/heatpump_optimizer/solve_gate.py:absorb_request GUARD_OFF 00d050e6: disposition names no site the inventory generates (old pin '    if refreshing:')
    |     - custom_components/heatpump_optimizer/solve_gate.py:absorb_request GUARD_OFF d99b351e: disposition names no site the inventory generates (old pin '    if gate.solving:')
    |     - custom_components/heatpump_optimizer/solve_gate.py:absorb_request RETURN_DEL 355fcbc3#2: disposition names no site the inventory generates (old pin '        return True')
    |     - custom_components/heatpump_optimizer/solve_gate.py:end_solve RETURN_DEL dc3f0631: disposition names no site the inventory generates (old pin '    return rerun')


STOPPED by orchestrator STOP (superseded by boxes at f2af59f1). Not run or killed, so not PASS or FAIL: class_ratchet, doc_claims, harness_headers, arch_score_head. env_drift_all rc=143 rows are kills by SIGKILL, not results. structure rc=1, mutation_table rc=1 are real results (see logs above). closures_no_copies rc=0.
