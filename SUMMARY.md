STATUS: PARTIAL
# D5 verifier, lens 2 of 3 (V2 independent), R12 pre-intake
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Input: r12pre/find/D5-k1 (51), -k2 (45), -k3 (178) = 274 findings.
Started 2026-12-19 16:21 UTC; this push 2026-12-19 16:32 UTC.

Method per finding: finder harness re-run at baseline and under its own perturbation in a detached worktree (both readings quoted in verdicts.jsonl), null control checked, plus an independent measurement written by the verifier against the code (metric definition per row). Verdict: confirm / refute (to the judge) / void (harness does not move under its own perturbation, or cannot run).

Verdicts recorded: 257 of 274; security/privacy findings dropped: 0; not yet verdicted: 17.
Totals: confirm=251, refute=6
- k1: confirm=40
- k2: confirm=39, refute=2
- k3: confirm=172, refute=4

Not verdicted: D5-k1-41 D5-k1-42 D5-k1-43 D5-k1-44 D5-k1-45 D5-k1-46 D5-k1-47 D5-k1-48 D5-k1-49 D5-k1-50 D5-k1-51 D5-k2-21 D5-k2-22 D5-k2-23 D5-k2-45 D5-k3-177 D5-k3-178

## Notes for the judge (per batch)
- k3-b4: D5-k3-93 refute (sweep.py docstring lists all 7 pinned units code_red reads; finder counted 17 pinned graders repo-wide). k3-110: 2 of 6 named C5 units are 39/37 words (finder splitter joins `# --- section ---` divider into prose).
- k3-b2: D5-k3-34 refute (finder c5count.py splits only before uppercase/quote; "…Tibber prices in. 25 in a whole-unit…" is 32+12 words). Same splitter artefact inflates D5-k3-59 (35 long, not 45; 9 of 36 named units fail), and single units in k3-38/39/47. D5-k3-60 stated perturbation path fails ModuleNotFoundError; in-place edit moves 1->0.
- k3-b5: D5-k3-130 refute (named sentence is 42 whitespace tokens incl. 4 bare `/`,`+`; 38 words with a letter/digit). Finder inputs tmp-c5/cov.json (k3-125) and tmp-c5/pert/entities.py (k3-123) absent from the finder branch; rebuilt to stated content. k3-125 C5 rider fails (39 words), C1 half stands.
- k3-b3: D5-k3-85 C2 refute (cited DESIGN.md rules 6.4/B3/B11/B13 resolve at origin tag archive/handoff/orch-machinery = 09174d94; finder harness reads only the local clone); its C5 part stands 8/9. k3-83 C2 sub-claim false (gen_table_rev3.py exists at tag archive/handoff/audit-r9-alt), C1 headline holds. k3-77 stated perturbation uses single backticks, file has double; as written it matches nothing. Near-miss C5 units (39-40 words, finder counts `--`/`...` as words or misses lowercase-led sentence): k3-73, 82, 83, 84, 85.
- k3-b1: 30 confirm. Named C5 units failing only under a letter-or-digit word rule (41-42 tokens incl. dashes): defrost.py L84, L623 (k3-15); dhw_learning.py L711 (k3-18); draw_range.py L102 (k3-24); dhw_planner.py L125 (k3-19). k3-16 is also a behaviour defect (two-integration device labels both roles tuya_local while tuya_local resolves {}). k3-7/8/9: ADR numbers resolve only to one-line roster summaries, no tracked decision text.
- k1-b1: 26 confirm. k1-13 stated perturbation omits double backticks (applied with them, moves). k1-2 part 3 (wood-tank rows) weaker: the Wood furnace row states it hides the probes; parts 1-2 hold. k1-18: 8 issue keys counted vs finder's 9, both above the stated three.
