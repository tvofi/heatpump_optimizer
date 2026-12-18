Fix review: merge c65194d6981442fc7f5c2e44f7304b4e25b27543

bus-nonce: 8b1856bbab990ccc534e01d8ccf594b0

## Scope

Round 2, delta review (owner 2026-11-09): `git diff 8f60f0ab1b29b5ce271b5d4209116ce963479e7f c65194d6981442fc7f5c2e44f7304b4e25b27543` plus the body. Previous verdict was `Fix review: merge 8f60f0ab1b29b5ce271b5d4209116ce963479e7f` (ref verdict/4328). The first-parent range has one commit, c65194d698, which merges e6953d4ca2. That side holds 2aa9ebf92a (a merge of origin/main 99d5cea938) and two authored commits, 2e47a6ba93 and e6953d4ca2. No file under `custom_components/` or `www/` is authored in the delta, so the D12 matrix is not reached.

## Evidence

- RESULT head: `gh api pulls/4328 .head.sha` = c65194d6981442fc7f5c2e44f7304b4e25b27543, the SHA measured; the body's `## Head` names it. ev/HEAD.txt.
- RESULT merge: `git merge-tree --write-tree origin/main c65194d6` exits 0.
- RESULT CI: `merge_train.py classify c65194d6 --pr 4328` printed `GREEN c65194d6981442fc7f5c2e44f7304b4e25b27543 pending: none red: none` (rc 0). The ciproxy/4328-c65194d6 RESULT.md reads `VERDICT: PASS` at target c65194d6, `MODE: SCOPED -- 8 script(s) run, 34 scoped out`, with selftests, structure, policy_lint, brief_lint and closure-no-copies all at rc 0. No red check, so no `## Red checks` answer is owed.
- RESULT main merge 2aa9ebf92a (`git show --remerge-diff`): it has three conflicts, and each resolution adds only what the body describes.
  - `README.md` Removal: this PR's 21-file list is unioned with main's integration-wide `scenario_offer` sentence. The `_off_restore` entry now says the entry's removal deletes it.
  - `docs/dashboard-card.md`: main's `show_scenario_savings` YAML line sits beside this PR's `currency` comment. The scenario-coverage paragraph was rewritten, and I checked it against the code:
    - heatpump-optimizer-card.js:19544-19553 shows a *partial* badge only when coverage is ≥0.5 and <1.0, and shows *other scenario* with no figure when the month was booked under another scenario.
    - scenario_savings.py:681-690 sets the figure to None below MIN_SCENARIO_COVERAGE, which `money()` renders as "—" (card.js:19514).
    - The new paragraph is true.
  - D6 `claims.py` RESULT header: set to 104/111, the merged tree's run.
  - claims.json/claims.md: merged by the d6_register driver (`LEDGER-MERGE: resolved`).
- RESULT 2e47a6ba93: docs/setup.md now says "up to five answers". config_flow.py:2947 builds `quick_setup`, `assistant_setup` and `assistant_setup_ai_task` only when `CONF_BUILDING_STRUCTURE` is not yet set, the last also only when `assistant_flow.ai_task_available(hass)`, plus `temperature` and `finish_now`: five at most. True.
- RESULT e6953d4ca2: the per-entry count now excludes `scenario_offer`. A delegated scout read, which I spot-checked against the subagent's file:line citations, found:
  - store.DOMAINS has 22 entries.
  - `scenario_offer` is the only one stored without an entry id: scenario_offer.py:34 `_OFFER_STORE_KEY = f"{c.DOMAIN}_scenario_offer"`. Every other domain's Store key carries `{entry_id}`.
  - tests/entities.py:1728 derives `_store_suffixes = set(DOMAINS) - {"scenario_offer"}` (21).
  So "in 21 files" per entry is true. The body's alternative not taken (a production per-entry/integration-wide marker in store.py) is stated with its reason.
- RESULT mutation proof, mutant C (my own; it targets the delta). README.md:405 was changed from `in 21 files` to `in 22 files`, in a worktree at the head. 22 is the count the pre-repair checks (`len(store.DOMAINS)`) would have accepted. All three repaired checks kill it:
  - D6 `claims.py`: `FALSE C83 README.md:Removal: the count in that sentence is 22`, `claims_false=1`. ev/mutC_d6.log.
  - `tests/doc_claims.py`: `1 of 473 checks FAILED`, `[README.md:405 store_domains: documented=22 measured=21]`. ev/mutC_doc_claims.log.
  - `tests/entities.py`: `1 of 3137 ENTITY CHECKS FAILED`, `FAIL the README's per-entry store-file count is the census, not a carried word [census is 21, README does not say 'in 21 files']`. Its other FAIL-prefixed lines are the planted self-test diagnostics the previous verdict recorded unchanged; they are not counted in its summary. ev/mutC_entities.log.
- RESULT head runs:
  - `tests/doc_claims.py` at the head: `ALL 473 checks PASSED`, derived `store_domains=21`. This re-derives the body's figure. ev/doc_claims.head.log.
  - The body's D6 head figures (claims_true=123, 104/111) are cited from ciproxy's scoped PASS and the regenerated claims.md, not re-taken.
  - The body's null-control figures (pre-repair `claims_false=1`, `1 of 473 checks FAILED` with measured=22) are consistent with mutant C's mirror image but were not re-run at the pre-repair commit.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. ev/vacuous_probe.txt.
- RESULT claim files, VERSION: the delta authors no golden, claim file, VERSION, manifest version or notes heading. Those changes in the range are main's own (the v10.4.15/v10.4.16 stamps), brought by the merge.
- RESULT prior findings: the previous verdict's two `root-cause-unanswered` notes (coverage-ratchet, pr-contract/coverage) are resolved. The body's `## Red checks` names them, and the head is GREEN. Its one carry (R11-DOCS-TRUTH-AUDIT screenshot pass, which needs #4324) is unchanged in the body's `## Forward-carry`.

## Findings

## Friction

- The frugal routing guard refused further inline reads after five operations. Log and code reads went to scout subagents, and their quoted lines are cited above. Carry: dismissed: seat tooling only, no effect on the verdict
