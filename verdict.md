Fix review: merge 7600d77f5eb49f01b60e592e76da5af0ec40e164

bus-nonce: 1ad93ee7145ac9e59b2f7c9970e7d44e
pending-ci: tests / arch-instrument, tests / coverage, tests / typing, tests / closures, tests / fast (3.14, 2/2), tests / browser, budget-raise-gate / budget-raise-gate, governance / instrument-self-tests

Round: 1 (first review of #4255; scope full, no reviewed head).

## Evidence

- RESULT head: the PR's live head (REST `pulls/4255`) is 7600d77f5eb49f01b60e592e76da5af0ec40e164, the head the body names and the head measured; author `hpo-author[bot]`.
- RESULT scope: three-dot diff from b6d33394 touches 7 files, all under `dev/audit/` and `dev/programme/delivery/`; no `custom_components/`, `www/`, `tests/` or gated-instrument line. `closure.py select --files <diff>` prints `MODE: SCOPED -- 0 script(s) run, 41 scoped out` (the new files are classified, ev/closure-select.txt). `tests/structure.py`: `STRUCTURE RATCHET PASSED`. No `*_budgets.json`, closures, INERT, golden or claim file moves (step 14: nothing to earn).
- RESULT step 1 mutation: no production line, so no mutant is drawn; `vacuous_probe.py` (round note) prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous-probe.txt). Probe self-tests at the head: `hunks self-test: PASS`, `d12_reach self-test: PASS` (ev/selftests.txt).
- RESULT step 2/9 harness: no finder's harness is named and none is owed for a root-cause record; the four probes are the RCA seat's own, disclosed as such in the body, and land in the tree.
- RESULT step 3/8 figures re-derived at this head, with refs fetched today (verdict refs into `refs/remotes/vd/*`):
  - `blocks.py --since 2026-12-05 --now 2026-12-12T16:50:21+00:00`: `verdicts 294, blocked heads 114, class-open 26, axis 17`; `WAITS closed 13 sum 169.4 h median 13.3 h; open 4 accrued 33.8 h; total 203.3 h = 26.4 h/day` -- matches the body exactly (ev/blocks-window.txt).
  - Null control `blocks.py --since 2026-11-01 --now 2026-12-04T00:00:00+00:00`: `class-open 36, axis 0` -- matches (ev/blocks-null.txt).
  - `lang_subsets.py .`: `LANG-SUBSETS: 15`; split card.mjs 6, features.py 3, card_browser.mjs 1, and the five the body calls legitimate at the lines it names -- matches (ev/lang_subsets-main.txt).
  - Detector property: `lang_subsets.py --diff <fork>...<head>` at #4222's blocked heads 2e068d4f and 89f1a265, each from its fork from main before #4222 merged (34f1196f), prints `SUBSET tests/features_surface.py:3220 missing=da,en,fi,nb`; at #4222's merged head (34f1196f^2) it prints 0 (ev/lang_subsets-diff-4222.txt). The body's control 61505848 is local and absent from origin; the merged head is my substitute control.
  - `enumerate.py d12-cells --pairs --repo .`: 22343 lines in 0.80 s; the three cells the body names are present. Ledger join: a ledger naming row 11 as written (`...=present & two_zone_mode=on`) leaves `pair CONF_LOWER_FLOOR_TEMP_ENTITY=absent & two_zone_mode=on	not run`; naming the absent cell joins it to its test and leaves the present one `not run` (ev/ledger-row11.txt, ev/ledger-row11-control.txt). The reviewer built these two ledgers.
  - `git grep -n "_last_house_sample\b" bbcb35e0 -- custom_components`: 6 lines -- matches. `git grep -i d12` over `tools/pr/prepr.sh` at b6d33394 and at origin/main: nothing -- matches.
  - Not re-derived: `review_carry.py 2e068d4f 89f1a265` now prints `CARRY` (`why: no branch-only commit`), because both heads are ancestors of main since #4222 merged; the body's `FRESH-REVIEW` was read while #4222 was open, and I could not reproduce that main state. The d12_reach two-rule table (29/27/26 and 2/14/14 of 81) and the shadow-run `1 line on 18` were not re-run.
- RESULT step 4 claims: the diff touches neither claim file three-dot; `INHERITED CLAIMS` is named in the body as `claims-autofix`'s (ci-autofix.md).
- RESULT step 5: `VERSION`, the manifest version and `RELEASE_NOTES.md` untouched (three-dot diff empty on them).
- RESULT step 6 D12: the diff reaches no D12 axis (no `custom_components/`/`www/` line); no matrix is owed. The body's language residue (10 test literals) is dispositioned below.
- RESULT step 10 carry: `carry_audit.py check --body` prints `CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)`; all four are `dismissed:` with reasons; the three proposals are round-end triage input, recorded in the RCA and in `bugclasses.json` `_rca` (read at the head).
- RESULT CI wait: classify polled 20:55Z..21:25Z, last `WAIT 7600d77f5eb49f01b60e592e76da5af0ec40e164 pending: gate red: none` (ev/classify.txt); pending contexts per the check-runs API listed on the pending-ci line.
- RESULT step 11 reds: at this head no check has failed; `tests / mutation` success, the rest queued at verdict time. Earlier heads (REST `check-runs` per commit): c641590c, 979f6fc6, 52e65c9b, 517ed00b none red; ac21fcb4 red on `governance / wave-script` (owed; answered in `## Red checks` with the existing cheaper detector, prepr's agreement lane), `governance / instrument-self-tests` (not owed; answered), `pr-contract / pr-contract` (job 150749981741: `[pr-body] check governance / wave-script is red and ## Red checks does not name it`) and `gate` (job 150750718830: `FAIL governance / wave-script ... pr-contract / pr-contract`), both downstream of the wave-script red.
- RESULT step 13: `git merge-tree --write-tree origin/main 7600d77f` exits 0 against origin/main cd983524 (ev/merge-tree.txt).
- RESULT step 15/16: no production line, no actuator path.
- Code read: `hunks.py` (one grammar reader, self-test plants an addition, a pure deletion and a deleted file in both modes) and `lang_subsets.py` (shipped set from `translations/*.json` at the tree read; `--diff` reads only added lines) read in full; no defect found.

## Notes

- Note: root-cause-unanswered: `pr-contract / pr-contract` and `gate` were red at ac21fcb4 and `## Red checks` names neither; both are consequences of the unanswered `governance / wave-script` red that the body now answers, so the cause and detector are already stated. Carry: dismissed: derivative of the answered wave-script red, no separate cause
- Note: figure: the body's repaired control 61505848 is local and not on origin, so a reader cannot re-run it; #4222's merged head 34f1196f^2 serves as the same control and prints 0. Carry: dismissed: substitute control reproduced in this verdict's evidence

## Findings

- Residual: the RCA's language class search leaves 10 test literals (tests/card.mjs 6, tests/features.py 3, tests/card_browser.mjs 1) that assert en/sv/de only, leaving da, fi and nb unasserted in those checks; reproduced by `lang_subsets.py .`. The PR records it as round-end triage residue and no live group owns those checks. Carry: dismissed: recorded in dev/audit/rca/R11-RCA-CLASS-OPEN-AXIS-D12.md for round-end triage, no receivable stage
