#!/bin/bash
# Merge-train self-test under three hand-applied refusal breaks (each in its own worktree), plus baseline from the batch run.
S=/tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad; P=$S/harness/G3_perturb.py
export PYTHONPATH=tests/hastub TMPDIR=$S/tmp-G3 HPO_PLANDATA=$S/tmp-G3/plan
F=tools/audit/seat/merge_train.py
(cd $S/wt-G3p && python3 $P $S/wt-G3p MT1_carry $F "'if \"CARRY: yes\" not in o:\n            raise self.carry_refusal(item[\"pr\"]'" "'if False:\n            raise self.carry_refusal(item[\"pr\"]'" 1700 -- python3 -I $F --self-test) > $S/tmp-G3/MT1.out 2>&1 &
(cd $S/wt-G3q && python3 $P $S/wt-G3q MT2_gategreen $F "'GATE_GREEN = (\"success\",)'" "'GATE_GREEN = (\"success\", \"failure\")'" 1700 -- python3 -I $F --self-test) > $S/tmp-G3/MT2.out 2>&1 &
(cd $S/wt-G3r && python3 $P $S/wt-G3r MT3_green $F "'GREEN = (\"success\", \"skipped\", \"neutral\")'" "'GREEN = (\"success\", \"skipped\", \"neutral\", \"failure\")'" 1700 -- python3 -I $F --self-test) > $S/tmp-G3/MT3.out 2>&1 &
wait
cat $S/tmp-G3/MT[123].out
