STATUS: FINAL

# R12 pre-intake verifier — D5, lens 1 of 3 (V1 reproduce)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Updated 2026-12-19T16:44Z.
Lens 1 = verifier.md steps 1 and 3 plus the perturbation: each finding's harness re-run as its header says, its stated perturbation re-applied and re-run in a detached baseline worktree, and its null control re-checked.

## Input
- r12pre/find/D5-k1 51 findings, D5-k2 45, D5-k3 178; total 274.

## Verdicts
- ruled: 274 of 274
- confirm: 270
- refute: 4
- security/privacy findings dropped (not listed): 0

## Refuted and void

- D5-k2-10 **refute**: R3 is a harness false positive: config_flow.py imports grid_fee at module level inside a parenthesised import (from . import (... grid_fee, ...) at :347-353), and the harness regex matches only single-line imports. The finding's 'module import of grid_fee that config_flow.py no longer has' is false. The other five hold: options_steps=25 not fifteen (x3), is_valid_spec at :3849 not :2658, and hacs.json says 2025.6.0.
- D5-k3-34 **refute**: The counted 45-word sentence at grid_fee.py:66 is two sentences: "Above this ... Tibber prices in." (about 32 words) and "25 in a whole-unit field is öre or cents, the classic 100× slip."; c5count.py does not split before a digit (text_ledger.SENT does), so the reading is a splitter artefact and the cited text holds no sentence over 40 words.
- D5-k3-112 **refute**: The harness reproduces (1 to 0), but the only flagged 66-word "sentence" is a 38-word prose sentence ending in a colon, joined to the first entry of an indented function-description list (live_handoffs ...). No prose sentence in the file exceeds 40 words, so the cited text does not show the claimed C5 defect.
- D5-k3-118 **refute**: The harness reproduces (1 to 0), but the 95-word "sentence" is an 11-word lead-in, then a four-row "condition -> owed X" table with no punctuation, then the next definition. The splitter merges them into one span. No prose sentence in the unit is over 40 words, so the cited text does not show the claimed defect.

## Seat notes

Cross-check by the lens-1 seat (not a verdict input beyond D5-k3-34): the 21 findings counted by k3's harnesses/tmp-c2/c5count.py were re-counted with the same script whose sentence lookahead also splits before a digit or '[' (as tools/audit/text_ledger.SENT does). Only D5-k3-34 (1 -> 0) and D5-k3-59 (45 -> 44) move; the other 19 read identical.

Runs that differed from the harness exactly as written (all recorded in that finding's reason):
- D5-k3-172..176: harnesses/chunks/c7_units.tsv is absent from r12pre/find/D5-k3; it was rebuilt from the 1200 chunk-c7 rows of LEDGER.tsv (two tab-separated columns) before the harness would run. Readings 4,1,2,1,2 then each -1 under the perturbation.
- D5-k3-77, D5-k1-13: the perturbation's literal pattern used single backticks where the source has double backticks; applied on the double-backtick text, it moved as stated.
- D5-k3-50: the finder's perturb_c5.py split a different sentence (still 2); the split described in the finding moved it to 1.
- D5-k1-34: optimizer.py has no trailing newline, so the appended perturbation line was put after a newline.
- D5-k1-16: tools/devices/measure_prefill_corpus.py imports only with tests/hastub on PYTHONPATH.
- D5-k3-60: perturbed copy run with tools/audit/seat on PYTHONPATH (topic_grammar.py).
- D5-k1-48/49: stale __pycache__ after same-size edits briefly read perturbed values on a revert; re-run with PYTHONDONTWRITEBYTECODE=1 returned the finder's baselines.

Count corrections inside confirms: D5-k3-177 harness reads 14, the claim lists 15 C1 units (4c222ced45 has no check); D5-k2-45 c9 'longest 101 words' detail is wrong (279 words at app_approve.sh:3), total 327 reproduces; D5-k3-110 two of six units count only via a merged '--- header ---' line; D5-k1-1 undercounts (docs/setup.md:7 repeats 'three answers').
No harness in this dimension is timing-based (thread_factor n/a throughout); load1 0.4-2.6 across all runs.
