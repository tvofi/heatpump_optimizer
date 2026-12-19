STATUS: FINAL

# D16 verifier, lens 1 of 3 (V1 reproduce: verifier.md steps 1, 3 and the perturbation)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees. Each finder's harness was copied from its `r12pre/find/D16-k{1,2,3}` ref to the path its header names. Started 16:41Z, final 17:00Z.

Input: 19 findings (k1: 3, k2: 11, k3: 5). Every harness was re-run as its header states, and every finding's perturbation and null control were re-run. All perturbations were in memory or harness flags, so no production file was edited. Every worktree's `git status` shows only the untracked harness directories. Every reading is a count, a simulated-clock duration or a deterministic model output. load1 was 0.26 to 1.65 on 4 CPUs and thread_factor was 1.000, so no number is contention-sensitive.

| verdict | n | ids |
|---|---|---|
| confirm | 18 | k1-1, k1-2, k1-3, k2-1, k2-3..k2-11, k3-1..k3-5 |
| refute | 1 | k2-2 |
| void | 0 | none |

Security or privacy findings dropped: 0.

## The refute (to the judge)

**D16-k2-2.** The headline reproduces exactly: 5 starts against a 1-run plan, stop gap -4.6 K, and 1 start with the loop removed. The stated mechanism does not. The claim says the stop memory's bound "sits below every write" and is "inert". An in-memory trace of `pump_arbiter._feedback_bounds` instead shows the negative gap makes the stop floor (inlet + 4.8 K) the binding lower bound on all 96 traced passes. Making `_note_stop` a no-op, or fixing the sign of its gap, cuts starts from 5 to 2. This seat re-ran both readings itself: 5, then 2 and 2. The stated perturbation (`nofeedback`) removes the whole loop, so it cannot tell the two mechanisms apart. The consequence stands; the mechanism needs re-wording.

## Severity views (lens 1 is not the reach/class lens; these are advisory)

- These views are lower than the filed severity: k1-2 to low (one 5-min leg, and the planner prices the same outcome); k2-6 to low (bounded to the rest of one step, like k2-5); k2-11 to low (the minimum run holds the compressor whatever is written); k2-8 to low-medium; k3-3 to low-medium.
- Method note on k2-11: its perturbation (MIN_RUN=0) moves the reading by switching the pump off. It does not keep the gate, so it is non-specific. The write log (30 C rewritten to 50 C during the hold) is what pins the mechanism.
- Method note on k2-7: its count of 2 is one wrong displace fanned out to two topics. A probe with one minute tick inserted shows the stated "no tick yet" precondition is required.
- Same mechanism across slices, for the judge to merge: k1-1 with k3-1 (a cycle that fails in its reads never runs the stale hand-back), and k1-3 with k3-4 (the heat-curve keys are not registered `stale=True`).

`verdicts.jsonl` carries per finding the baseline, perturbed and null readings quoted verbatim, the commands, the attacks and their outcomes, and the reason.
