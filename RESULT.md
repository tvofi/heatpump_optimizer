Fix done: 9822479207ad00ec6f233f3ebd6aed107f5543f1
Branch handoff-wip/r13-sysid-one-fit-b, on 3a848450. No pull request; no scoped gate or archscore run.
Point 1: new check, windy night then calm, ends adopted; the keep-samples mutant dies on it.
Point 2: a finished fit wider than the bar, where the worst weather read would keep a noise-free night out and calm would not, waits: no last_run, same words; within the bar it is judged as before; 200 samples end the wait. Judged at the run's end, so the heating runs out first.
Checks (features_model): wait and reason, last_run and 200 samples red before; kept-when-enough, exact-bar and too-wide-calm are controls. Docs unchanged, now true.
Hand mutants, all killed: keep samples, no calm check, no bar, <= to <, no worst-weather guard, min for max weather, last_run set first.
Whole at head, all rc 0: features 6417, features_model 1248, entities 3534, doc_claims 493, structure passed (long sysid.py comments tightened; no budget moved).
Mutation table: 2 dead ledger rows removed; the 8 new sites are UNPINNED (pin drive stopped by me after 2.5 h, before any site). Carry: R13-SYSID-ONE-FIT
Note: my drive restarts the model house at calm equilibrium when the wind drops; without that the calm night read +-15 % (house still settling for hours). Carry: R13-SYSID-ONE-FIT
Review note, LEARN-EVIDENCE TypeError for the second to merge. Carry: R13-SEAM-LEARN-EVIDENCE
Review note, forecast accuracy unscored while waiting. Carry: dismissed: base does the same, 200 samples end it.
Review note, merge only after STEP-KERNEL. Carry: R13-SEAM-STEP-KERNEL
