# BLOCKED: fixer-build-r11-ci-case-select -- no part of design/R11-CI-CASE-SELECT 25fa1f76 remains to build

Stop by the brief's own rule ("build only the parts of 25fa1f76 that main does not already deliver; if none remain,
push a BLOCKED.md to handoff-wip saying so and stop"). Measured at f4f215ea0a (origin/main 3deb75ef54 moves only
#4119's case_closures re-index and changes nothing below).

## What main already delivers, part by part of 25fa1f76

- **P1** (splitter, runner, recorder, table, `derive_closures.sh --cases`, evidence 1-3, ledgermerge arm): #3896
  (658fcae30b). `.gitattributes:33` carries `tests/case_closures.json merge=ledgermerge`.
- **P2** (plan, selection rules i-v, fail-safe, run.sh wiring, sample composition, evidence 4): #3956 (c0dd3f3f2d),
  `tests/case_select.py` `plan`/`draw`/`sampled`, `tests/run.sh:372` (`case_select.py run <script> --sample`).
  Design P2 (b8546515c2) closed its own re-cut unshipped by its stop rule.
- **P3**: replaced whole by design P3 revision 2 (708c6fc73c). Part A shipped as #3980 (4ef8f59891): `at`
  fail-safe (`ancestry_problem`), `stale`, `underscoped`, replace-only `--cases --single`, table INERT.
  Part B (nightly `case-closures`, writer, `automerge-check`, ci-autofix.md/standing-dispatch.md rows) is refused by
  design P4's census (ef7ed3e695, landed by #3986 19a1d2835f): gain_day <= 160 s against cost_day >= 1599 s.

## What is left, and why none of it is buildable by this seat

- **Evidence 5 (soundness replay over mutation-ledger pins) and the measurement table.** No entry in
  `tests/case_closures.json` at main carries a usable `at` for features.py, entities.py or features_plan.py (`at`
  is empty), so every plan of those scripts reads FULL (`entry describes no ancestor text`). `python3
  tests/case_select.py stale` at f4f215ea prints STALE for all six case scripts (features.py 60 of 253 spans moved,
  header moved; entities.py 25 of 67; features_model.py no entry). A replay over FULL plans measures nothing; it
  re-gates with part B (P4 section 3: the owner's FRACTION ruling, or P2a/P2b shrinking the header/gate FULL arms).
- **The gate-scoping.md `CASES:` key-line sentence (carry key-line).** Policy, and withdrawn by #3980: the file sits
  at its `files_tokens` cap (policy_lint: 818 > 794 for the shortest form). It waits for the owner's choice of a
  payment or a raise; a fixer may not take either.

## Carries

- Carry: R11-CI-CASE-SELECT-P3 (item key-line) -- unchanged, owner's call (payment or `files_tokens` raise).
- Carry: R11-CI-CASE-SELECT-P3 (items b8ee0927) -- FRACTION ruling still pending; it is what would re-open part B
  and with it evidence 5.

No code, no pull request, no D12 surface (nothing under `custom_components/` or `www/` touched).
