Fix review: merge 8f60f0ab1b29b5ce271b5d4209116ce963479e7f

bus-nonce: 5eec97e76040b974bb186ff5d6de1220

## Scope

First review of this head; full review. Non-production diff (18 files: README.md, ROADMAP.md, docs/, three blueprints, the D6 register, tests/entities.py, tests/doc_claims.py, one delivery row). No line under `custom_components/` or `www/`, so no D12 matrix is reached and no `--kernels` run is owed. `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched (`git diff --name-only <merge-base>...<head>` over them prints nothing).

## Evidence

- RESULT head: the PR's live head is 8f60f0ab1b29b5ce271b5d4209116ce963479e7f (`gh api repos/tvofi/heatpump_optimizer/pulls/4328` `.head.sha`), the SHA measured here; merge base 173db73555bcffc771bffa235a073468fe63deec. ev/HEAD.txt.
- RESULT merge: `git merge-tree --write-tree origin/main 8f60f0ab1b` exits 0, no conflict. ev/ci_and_merge.txt.
- RESULT CI: `merge_train.py classify 8f60f0ab1b --pr 4328` prints `RED 8f60f0ab1b29b5ce271b5d4209116ce963479e7f pending: none red: gate` (rc 1). The `gate` job's log reads `FAIL pr-contract / pr-contract: failure (run 50010416508)`. Per the brief (owner remedy 2026-12-16), the cloud CI ref ciproxy/4328-8f60f0ab RESULT.md is read in place of the GitHub gate: `VERDICT: PASS` at this exact head, `MODE: SCOPED -- 8 script(s) run, 34 scoped out`, selftests rc 0, structure rc 0, policy_lint/brief_lint rc 0, closure-no-copies rc 0. ev/ci_and_merge.txt.
- RESULT mutation proof, mutant A (planted count): README.md line 405 `in 21 files` -> `in 99 files`, in a git worktree at the head. `tests/entities.py` prints `FAIL the README's store-file count is the census, not a carried word [census is 21, README does not say 'in 21 files']`; `tests/doc_claims.py` prints `FAIL every count of a tree-measurable set ... [README.md:405 store_domains: documented=99 measured=21]`; D6 `claims.py` prints `FALSE C83 README.md:Removal: the count in that sentence is 99`. Killed. ev/mutA_*.
- RESULT mutation proof, mutant B (my own, beyond the body): the `slab_state` suffix deleted from the README list with the count left at 21. `tests/entities.py` prints `FAIL the store files it says are left under .storage are exactly the ones the store registers [documented [...20...], code keeps [...21...]]`; D6 `C82` reads FALSE. Killed: the set check is not only a count check. ev/mutB_*.
- RESULT the head carries neither census FAIL line: the head entities log's first FAIL is at line 2023 (`a3:roster` ...), the same planted self-test diagnostics present unchanged in both mutant logs and named as diagnostics in the ciproxy RESULT. My local head `entities.py` and `doc_claims.py` runs hit my 230 s / 100 s timeouts (rc 124) before their RESULT lines; the head's full pass of the scoped scripts is cited from ciproxy, not re-taken (fix-review.md step 11, cite CI's heavy runs).
- RESULT D6 at the head: `claims_true=123 claims_false=0 claims_stale=0 claims_unverifiable=2`, `config_defaults_compared=100`, `config_ranges_compared=107`; matches the body's 98->100 / 105->107 (head side re-derived; base side not re-run). ev/head_d6.log.
- RESULT figure: `store.DOMAINS` has 21 entries at the head (python import), and README.md:405-436 lists exactly those 21 suffixes, none missing or extra.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT claim spot-check against code at the head (delegated read, then checked): Run System Identification raises `ServiceValidationError` (button.py:172,179); Cost Power Headroom `_attr_entity_registry_enabled_default = False` (sensor.py:2516); `manual_override` always published (sensor.py:1696); wood lead time in step `building` titled "Heating system and heat storage" (config_flow.py:1826, translations/en.json:954); finish menu up to four entries (config_flow.py:3000-3002); thermal mass `when=_single_zone` (config_flow.py:1837); card currency precedence matches `currency()` in heatpump-optimizer-card.js:9588-9595; `const.PRIVATE_ENTITY_ID` includes `device_tracker`; `grid_fee.SWEDEN_CATALOG` labels only Ellevio and Göteborg Energi. The frontend claim ("registered automatically only in storage mode") is read against frontend.py:99-108, which returns only on `mode == "yaml"`; Lovelace has two modes, so the sentence holds.
- RESULT claim files: the diff touches neither `tests/golden/claimed_drift.txt` nor `card_claimed_drift.txt`, and no golden fixture; nothing to compare.
- RESULT forward-carry: carry_audit at the head `2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)` (R11-AI-SETUP-ASSISTANT-P3 and R11-DOCS-TRUTH-AUDIT, both resolved on origin/handoff/audit-r11-roster). The own-group carry is the design's named final delta pass (screenshots needing #4324), not further work by this frozen branch.

## Notes

- Note: root-cause-unanswered: `tests / coverage-ratchet` (owed set) is red at this head and `## Red checks` does not name it; pr-contract fails on exactly that (`ERROR [pr-body] ... check tests / coverage-ratchet is red and ## Red checks does not name it`). Its log reads `FAIL config_flow.py coverage 94.64 % >= 100.0 %`, `5 below` 95 %, measured after `tests / coverage` was cancelled (started 08:30, cancelled 10:01), and this diff changes no production line, so the coverage drop is not this diff's; the body still owes the named answer. Carry: dismissed: paperwork note on this PR's body, resolved at merge (C5), no later stage constrained
- Note: root-cause-unanswered: `pr-contract / pr-contract` and `tests / coverage` (both in the owed set) are red/cancelled at this head and not named in `## Red checks`; the first follows from the coverage-ratchet note above, the second is the starved-CI cancellation the ciproxy remedy covers. Carry: dismissed: paperwork note on this PR's body, resolved at merge (C5), no later stage constrained

## Findings

none

## Friction

- seat_comms heartbeat loop was not started (init ran; a frugal routing guard refused further inline reads, so log reads went through extractor subagents). Carry: dismissed: seat liveness only, no effect on the verdict
