STATUS: FINAL

# R12 pre-intake judge: D5

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktree). Started 16:50 UTC, final 17:26 UTC.

## Input
find/D5-k1 51, find/D5-k2 45, find/D5-k3 178 = 274 findings; verify/D5-L1, -L2, -L3 274 verdicts each (exact heads in `JUDGE.json`).
Cross-dimension check: `git ls-remote origin 'refs/heads/r12pre/judge/*'` at 17:25 UTC lists D15 (empty issues.jsonl) and D8 (7 issues: room separability, schedule DHW share, preheat_weather, ENUM unknown, hybrid_source name, second entry names, finalize button). No D5 finding shares a defect or perturbation with them; 0 cross-dimension duplicates.

## Rulings
received 274: real 269, void 4, duplicate 1. Security or privacy findings dropped: 0. Issues to file: 30 (`issues.jsonl`).

- void: D5-k3-34, D5-k3-112, D5-k3-118 (sentence-splitter artefacts: the counted span is two sentences, or a sentence joined to an unpunctuated list or table; judge read of the text gives no sentence over 40 words in the named unit), D5-k3-130 (42 tokens incl. four bare `/` `+` operators = 38 words).
- duplicate: D5-k2-36 -> D5-k1-1 (docs/setup.md finish menu count; evidence folded into the survivor's issue).
- refuted-by-a-lens but real (narrowed, reasons in JUDGE.json): D5-k1-29 (fix target is dev/audit/rounds/round3/D2/window_size_sweep.py), D5-k2-10 (5 of 6 statements; grid_fee import exists at config_flow.py:353), D5-k2-18, D5-k2-43 (weakened), D5-k3-85 (C5 only; tag archive/handoff/orch-machinery = 09174d94 on origin resolves the C2 half), D5-k3-93.
- severity: D5-k3-149 and D5-k3-177 medium -> low (comment only, developer reach). D5-k2-35 stays medium (user-facing basis of the published saving).

## Judge re-measurements at baseline (load1 0.5-0.7; no timing harness, thread_factor n/a)
- D5-k1-1 finish_menu.py: rendered_menu_entries=4, doc_count_contradictions=3; setup.md:126 three->four: 2 (moves).
- D5-k2-35 wood_cost.sh: stale_no_deduction_sentences=3 (reproduced).
- D5-k2-28 c1_orchestrator_tick.py: contradicted_comments=4 (reproduced, incl. --grace-hours not reaching Tick).
- D5-k3-16 h_device_prefill.py: 2 (reproduced).
- D5-k3-177 harness_c8.py: contradicted=14 (claim says 15; corrected in the issue).
- D5-k3-149 header harness: 36 (reproduced).
- D5-k3-93 header harness: 12 (reproduced).
- By reading at baseline: grid_fee.py:66 (two sentences), sweep_gantt.py:9-13, verdict_audit.py:10-14, measure_prefill_corpus.py:15, config_flow.py:347-353, features_plan.py:4326-4329, how-it-works.md:9-11 and :1555-1565, git ls-files window_size_sweep.py, git ls-remote archive/handoff/orch-machinery.

## Grouping
Docs: one issue per doc seam and fix (12). Code comments: two standalone behaviour-carrying findings (orchestrator_tick --grace-hours; device_prefill source credit), then by owning directory and fix kind (false/stale reference vs C5 sentence length), groups over 25 findings split in two (16 issues).

## Leads not ruled (no harness)
- measure_prefill_corpus.py chosen() docstring (:208) holds a ~51-word sentence (lens 2), in a unit no finding names.
- coordinator.py:3560 `_tail_freeze` docstring names reason `supply_hold`, emitted string is `supply_held` (k1 lead, D5-s3 cell).
