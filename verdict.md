Design review: revise 569de9a7ef2cadd5b722b9569c8a14ef8e37a348 architecture-unsound

Reviewed: design.md at 569de9a7ef (unchanged since the handoff's 81c1fc8e52); the tree read at the note's base b34a7a2386; roster entry R11-ARBITER-PLANT on handoff/audit-r11-roster. Seat tokens: not reported by this harness.

## Revise points

1. architecture-unsound — design.md:102 (acceptance), :139 (c1-binder), :153 (decision routed). The acceptance "fast_prelude.py on each target after the extraction writes imports only" is met only under the corrected binder: under the tree's `features_block._binders` the after-extraction preludes still replay the `_pa` stores and copy `_pa_orig_*`/`_pa_ticks` (spike/census_b34a7a2386.txt, `--faithful` rows: frost patch=3 copy=3, p1p2 patch=5 copy=4), and the note proposes fixing that binder inside this group's pull request. That is a design relying on a grader's new behaviour inside the pull request that changes the grader (design-review.md step 2). Fix wanted: either the binder fix and the duplicate-START refusal land first as their own change (named in `after`, with their self-test arm red on the tree's binder), and this design's acceptance runs on the merged instrument; or the acceptance is restated against the tree's `features_block.py` at the fixer's merge base, naming the store-replay lines as the only permitted non-import prelude statements. Offering "lands in this group" as an option is the defect; the remaining choice between the two is the orchestrator's.

2. harness — design.md:98-100 (failing test first). The guard is keyed on "a name the `plants` module binds"; at base no such module exists, so the guard passes on today's code and is red only on a constructed intermediate state ("the module added and the copies kept"). Fix wanted: a guard that is red at b34a7a2386 — e.g. keyed on a seam script's top-level statement that is a same-text copy of a binding in tests/features.py (or, after, the plants module), with R7's resolution rule; at base it fires on tests/features_plan.py's six copies (`_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan`, `_ds_pkg`, confirmed by this seat's own grep of the 61 names over tests/ and dev/audit/harnesses/), green after. State how `_ds_split` (kept by R7) is treated so the guard is not red after the extraction.

3. architecture-unsound — design.md:119 (hot files) against :100 and :139. The guard lands "as a refusal beside the freeze's", i.e. in dev/audit/harnesses/features_freeze.py (refusals run by tests/entities.py), and the binder note edits tools/audit/seat/features_block.py, which R11-CI-CASE-SELECT's design builds span runs on (its design.md:18-19, :34). Neither file is in the hot list or the roster's `files` (`tests/features.py` only), so the overlap and serial position in section 6 are judged on an incomplete set. Fix wanted: name the guard's home file and every file the group edits in the hot list, and re-map the overlap against open PRs and the CASE-SELECT designs for those files.

## Checked and holding

- Seam: one new test module `tests/plants.py`; the name avoids features_freeze.py:165-167's `features` last-component refusal; the worker_deadlines.py precedent holds at base (tests/closure.py:127 `NOT_A_TEST`, tests/run.sh:490 and :844 skip lists). No production module and no write path into another module's state.
- Sibling sites: the 61 names in spike/symbols.txt have no top-level binding outside tests/features.py except the six copies in tests/features_plan.py the note names; class closed at base.
- Cost: 60 statements / 367 lines moved plus an import line, a guard and closure/run.sh classification fits L.

## Decisions routed (no revise points)

- decision: orchestrator — R0 narrows the brief's extraction list (design.md:155): span-local `_r11ar_`/`_hsr_`/`_sw_`/`_p8_` helpers and the `_cp_`/`_mr_`/`_fb_` ones part B does not read travel with their spans instead of entering the plant.
- decision: orchestrator — the carries 788ffda3 (FROST-HOLD's span to #3845's seam script) and 76e9daca's move half (needs `button`, `entry_config`, `store` assigned in `features_freeze.SEAMS`) are not built by this design (design.md:125-132); where they go while they wait needs a destination, since this group is their only receiver.
