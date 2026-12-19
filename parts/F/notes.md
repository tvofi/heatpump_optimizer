universe=2673 examined=2673

Seat D6-s7, part F. Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (read-only /home/user/wt; perturbations in /home/user/wt-F, reset after each, `git status --short` empty at the end).
Units: 2623 in dev/programme/plan-2026-09-open-issues.md, 50 in docs/CONTRIBUTING.md (2667 sentence, 6 code).
units.txt truncates unit text at about 200 characters, so full unit text was rebuilt from the documents
(h/full_units.py -> h/units_full.tsv, 2673 rows, 3 prefix matches fell back to the unit's own text).
Harnesses are under /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partF/h/.

## How every unit was examined

- Plan, mechanically, all 2623 units:
  (a) every backticked repository path checked for existence (h/plan_paths.py; h/tokens.py over units_full.tsv
      for bare basenames and relative round paths);
  (b) every backticked identifier of 6+ characters that looks like code (underscore or camelCase, 366 distinct)
      grep'd across custom_components/, tools/, tests/, .claude/, .github/, dev/governance/, dev/audit/README.md
      and dev/programme/HANDOVER.md;
  (c) every `tests/x.py` + symbol pairing (5) checked.
  Then each unit with a present-tense claim about the tree was read by hand: the sections Why this order,
  Delivery status preamble, Round template, Standing rules, Model routing, What the runner changes, When a
  merge turns main red, Documentation discipline, and the UX programme figure notes.
- Plan units that are dated history (per-merge delivery rows "- [#N] — merged <sha> ...", round-9 disposition
  rows, CLOSED items, "measured at <sha>" figures, harness RESULT values from earlier rounds, wave-table
  statuses) are records of past events, not claims about the current tree. They are non-claims under the
  task's rule. Statements of plan or intent are non-claims too.
- CONTRIBUTING: all 50 units read and checked one by one against the code that decides each rule (below).

## Non-findings: claims that held

### docs/CONTRIBUTING.md (each against the deciding code)
- Decision 0017 is under dev/governance/decisions/: `ls dev/governance/decisions | grep 0017` -> 0017-outside-contributors-are-adopted-on-our-machine.md.
- Allowlist / pr-contract refusal: tools/pr/outside.py:76 ALLOWLIST=dev/governance/config/outside_contributors.json (exists); check() returns 3 NOT OUTSIDE for an unlisted author, and .github/workflows/pr-contract.yml:372-390 passes it to policy_lint's author arm, which refuses non-App authors (policy_lint.mjs:7646).
- Branch name (letters/digits/._-/, <=100, starts alnum, not main): outside.py:80 HEAD_REF `[A-Za-z0-9][A-Za-z0-9._/-]{0,99}` fullmatch plus `ref == "main"` refusal (shape(), :343). Self-test pins x*100 admitted and x*101 refused.
- Target main: shape() refuses base != repo:main. One PR per head: other_pulls() (:351).
- Never edit VERSION / manifest version / RELEASE_NOTES.md heading: root files are class R (refused(): "/" not in path and != README.md); manifest version change refused (check(), MANIFEST).
- MIT licence: LICENSE line 1 "MIT License"; ../LICENSE resolves from docs/; NOTICE exists.
- Paths table, all three rows: Rules.refused/free/classify (outside.py:203-229) match row by row. `python3 -I tools/pr/outside.py --self-test` -> "266 checks, 0 failed", including the R/F/O class pins. "some files under dev/audit/" are owner-read: classify over CODEOWNERS-owned dev/audit files -> 4 O, 1 R (dev/audit/README.md is policy).
- New tracked file outside docs/, golden fixture, budget edit cannot be accepted as written: tests/closures.json, tests/golden/, *_budgets.json and tests/closure.py (GATE_FILES/INERT) are class R; an unclassified new file fails tests/entities.py.
- CI scoping: GATE_SCOPE=auto over tests/closures.json; machinery lanes stand down on all-product diffs (tools/ci/prelude.py:405-414 machinery()); CodeQL skips a PR diff outside ANALYZED_PREFIXES=(custom_components/, codeql_scope.py, .github/) (tools/pr/codeql_scope.py:91). Executed `codeql_scope.py decide` on tests/entities.py, docs/setup.md, README.md -> skip on all 3 legs. Push always analyzes (codeql_scope.py rule); push in full on PRODUCTION_PREFIXES/FILES (custom_components/, hacs.json, README.md, LICENSE) and NEVER_LIGHT (.github/) (prelude.py:117-119).
- Review: dev/governance/roles/fix-review.md exists. tools/audit/seat/bus.sh adopt_from_main (:420-488) requires VERDICT.md plus ev/ only, regular files, ev path charset `^ev/[A-Za-z0-9._/-]+$`, comment first line == VERDICT.md first line byte for byte, a `review-commit: <sha40>` line, a merge verdict naming the live head, the comment author = the allowlist entry (outside.py check --comment). push_verdict refuses evidence naming no head (bus.sh:337).
- Owner approval: READ_LINE `^Outside read: ([0-9a-f]{40})$` (outside.py:82); AGENT_DECLARED (tools/policy/budget_raise_gate.py:100) matches seat(s), mandate, orchestrator; a later CHANGES_REQUESTED or DISMISSED review is decisive and voids the approval (owner_read, DECISIVE).
- Prose and instructions (lines 3-5 framing, 40-42, 52 "normally", 81-86 instructions, 97 "Write nothing else"): no falsifiable content beyond what is checked above.

### dev/programme/plan-2026-09-open-issues.md
- 72 backticked repository paths resolve (h/plan_paths.py: present=72), e.g. tests/structure_budgets.json, tests/golden/claimed_drift.txt, .claude/workflows/wave-3l-groups.json, dev/governance/roles/fix-review.md (L2059).
- Mechanisms named in present tense that exist and behave as stated:
  - env_drift.may_drift_error (tests/env_drift.py:1489);
  - checkRecord / recordRegion / checkRowFreeze / ROW_FREEZE over DISPOSITION_FILES (policy_lint.mjs:2003-2046, 2278, 2502). recordRegion reads only the Delivery-status section, row files and the handover (L1327-1336 holds, apart from the stale docs/delivery/ path counted in finding 2);
  - web-fix-wave.js RANK haiku<sonnet<opus, tierOk, throws when the reviewer ranks below the fixer, logs "MAIN IS RED after" (.claude/workflows/web-fix-wave.js:91,92,356,470);
  - stamp.py REST fallback and --allow-red (tools/release/stamp.py:30-32, 830-833);
  - tests/gate_lock.py needs-lease (:1279); closure.py select (:3244, :5374); env_drift.py --all; golden.py --record/--only; tests/card_browser.mjs exists;
  - bus.sh verdict_sha; rules_sync.mjs generation;
  - tests/plan_view.py HPO_PLAN_TWO_ZONE (2 hits); docs/img/card/make_card_figures.mjs checks house_temp; docs/img/model/make_model_figures.py uses dhw_schedule.hour_in_windows (:38, :260);
  - docs/ INERT (closure.py:307); closure.py is a GATE_FILE; tests/entities.py checks docs/architecture.md counts (:1199-1214); README licence badge target is absolute (README.md:14); .claude/hooks/session-start.sh runs `git rev-parse --is-shallow-repository` (:91; the plan's ":31" is pinned "at d08a56a", so it is history);
  - the pin _d0_restart_keeps_only_a_real_drop is in tests/features.py:7364.
- Same-kind count control: L1320 "seven ... friction issues", 7 listed (h/plan_count.py null control, diff=0).
- Identifier sweep: 366 distinct code-like identifiers, 335 found in the live tree. The 31 not found are all historical: harness RESULT keys from earlier rounds (S1_killed_by, adopted_cells, specs_rejected, ...), symbols the plan itself says were removed (_DC_DEFAULT_KEYS L954 "named" in the past tense; wood_tank_soc "no longer reads"), triage-era constants (_MULTI_START_SOLVES, L168 triage row), a session id, and an external HACS field (category_id).

## Non-claims (counted as examined)
- About 120 missing-path citations in dated delivery rows and closed items (h/plan_paths.py --list: 149 missing citations in all, 29 present tense). Examples: "#610 merged d5d8c4a, docs/decisions/0001-...". These record what a past merge touched.
- Line-number citations pinned to a historical SHA (env_drift.py:2007, coordinator.py:832, optimizer.py:529, prepr.sh:322, tariff.py:507, legionella.py:521, features.py:4038, const.py:1138, claim-files.md:47, session-start.sh:31): recorded "at <sha>", so they are not checked as claims about the current tree.
- Hypothetical example paths the plan presents as invented: tools/audit/round2/anything.py, docs/COMMON.md, docs/fixer.md, docs/gate-scoping.md, docs/Zednotes.md, seatnotes/x.md. Also branch and ref names (ci/delivery-ledger, handoff/*, claude/*, policy/*, v*..origin/main), external repositories and actions (actions/cache, hacs/integration, tvofi/tuya_heat_pump), and fork-side files (VERDICT.md, ev/).
- Headings, wave tables of past status, model-routing history, plan/intent statements.

## Coverage gaps
- GitHub issue and PR state cited throughout the plan (open, closed, comment ids, merge SHAs) was not checked: the task says not to read GitHub. That covers most delivery-row and disposition-table units; they are history.
- Live wall-clock and timing figures in the plan (gate minutes, CI durations) are historical measurements and were not re-taken.
- CONTRIBUTING's CI lane behaviour was checked against prelude.py and codeql_scope.py by reading and executing their decision functions, not by running a GitHub Actions workflow.
- Plan units in the long Open friction, Carried findings and delivery-row sections were covered by the mechanical path, identifier and symbol sweeps plus a present-tense grep (currently/today/still/now/refuses/stays in the tree), not by reading every sentence closely. A present-tense mechanism claim with no backticked path or identifier in it could have been missed there.
- `text_ledger.py check --plant` was not run: the task asked only for findings.jsonl and notes.md, with no row ledger.

## Same-file grouping note
Findings 2-4 are all in dev/programme/plan-2026-09-open-issues.md. D6.md's method says one finding per file, while the task brief says to group by phenomenon. They are kept separate because each has its own harness and mechanism (path existence, closure selection, page-internal count). A verifier may merge them.
