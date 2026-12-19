# Sub-seat health (D11 M3) — non-findings

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Commands run from a detached worktree root, `HPO_PLANDATA` private.
Harness paths are as the parent will place them (`dev/audit/rounds/round12/D11/s2/<script>`).

## 1. Size and direction

- **Every per-file cap holds.** `python3 dev/audit/rounds/round12/D11/s2/budget_headroom.py --lint`:
  `RESULT capped_files=58`, `over_line_cap=0`, `over_token_cap=0`, `budgets_errors=0`, `lint_rc=0`
  (`node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`).
- **Zero headroom (data, not a finding — the budget file keeps per-file caps at zero headroom deliberately):**
  `zero_headroom_lines=34`, `zero_headroom_tokens=29` of 58. Line-zero files: .claude/rules/{defect-root-cause,ratchet-budgets,writing-for-agents,claim-files,brief-citations}.md,
  dimensions D0 D1 D2 D3 D4 D5 D8 D10 D11 D12 D13 D14 D15 D16 D17, D9-criteria, D10-criteria, roles COMMON architect-planner root-cause standing proposal-triage verifier standing-merge evaluator plan-review standing-roster standing-tick, .github/PULL_REQUEST_TEMPLATE.md.
- **Aggregates hold within the band:** always-loaded 3610 / cap 3349 (+500 = 3849, headroom 239); corpus 72271 / 72206 (+500, headroom 435);
  role fixer 6269 / 5852 (+500, headroom 83 — the tightest); role record 7237 / 7405; role policy 9988 / 9958 (+500, headroom 470).
  `aggregates_over_cap_plus_band=0`; 4 of 5 sit above their recorded cap but inside the band, which `_band_note` permits.
- **Caps are alive.** Appending one line to dev/governance/dimensions/D11.md (126/126): `over_line_cap 0 -> 1`, `over_token_cap 0 -> 1`,
  bare lint `budgets_errors 0 -> 2`, `lint_rc 0 -> 1` (`ERROR [budgets] tools/audit/briefs/D11.md: 127 lines exceeds its cap of 126`; the row is keyed at its old path, as `_keys` documents).
  `node tools/policy/policy_lint.mjs <file>` and `--budgets` do not run the budgets class (both rc 0 on the perturbed tree): the refusal is the no-argument CI run only, as the HANDOVER trap at line 1463 states.
- **The 10 canonical rule sources (dev/governance/rules/*.md) carry no cap of their own but are capped through their generated copies.**
  Appending a line to dev/governance/rules/defect-root-cause.md: `rules_sync.mjs --check` -> `RULES-SYNC: 2 file(s) out of date`, rc 1; after regeneration
  `--budgets` shows `.claude/rules/defect-root-cause.md 152 151` (over its cap). Corpus filter: 68 files = 58 capped + 10 sources.
- **Direction: flat.** `python3 dev/audit/rounds/round12/D11/s2/corpus_direction.py`: `merges_in_window=116`, `merges_touching_corpus=2` (#4302, #4345),
  `lines_added=11`, `lines_deleted=11`, `added_per_deleted=1.000`, `files_grew=0`, `files_shrank=0`. Cross-check `git diff --numstat dc0facba HEAD -- <corpus>`: 2+9 / 2+9.
  The budget file's recorded history figure is 6.8 added per deleted; this window is 1.0.

## 2. Recurrence

- With the window enumerator perturbed past the stamp commit (finding D11-k2 stamp-subject), `--stats` printed the histogram over all 116 merges (output kept as stats_p1.txt).
  Over-threshold ids with a root-cause record (a dev/audit/rca/**/*.md naming the key): class-open (22 PRs; 15 records), tools/audit/briefs/fixer.md (18; 7),
  head-moved (rework) (11; 1), mutation-vacuous (10; 8), .claude/rules/gate-scoping.md (10; 2), harness (5; 97), .claude/rules/ci-autofix.md (5; 1),
  metric-gamed (4; 3), ci-red (4; 8), tests-red (3; 3). `python3 dev/audit/rounds/round12/D11/s2/recurrence_rca.py`: `keys_over_threshold=14`, `keys_without_rca=4`.
- The verdict-coverage line itself: `71 of 116 merged pull request(s) in the window carried a parsable verdict` (record/ci/untyped merges); reported for D13/conformance siblings, not graded here.

## 3. Staleness

- **Decisions:** 18 files enumerated. Supersession chain consistent: 0005 superseded-by 0009; 0006 superseded-by 0007; 0012 revoked by 0014 and 0014 says so;
  0008/0009 effective-when conditions are closed by their 2026-09-17 status notes. Mechanisms named in status lines exist: tools/pr/app_push.sh, tools/pr/app_approve.sh
  (0017's correction of 0011's path), tools/policy/budget_raise_gate.py and .github/workflows/budget-raise-gate.yml, .github/CODEOWNERS, dev/audit/config/objective.json,
  tools/audit/check_scopes.py, designer.md / architect-planner.md / proposal-triage.md, tools/audit/seat/pulse.py, stamp.py `--bump major` refusal (decision 0016).
  0010 holds: all 116 window merges are two-parent merge commits. 144 of 158 path tokens in in-force decisions resolve (directly or via tests/layout.json).
  Branch-pinned citations: 30c57744a (0014, 0015) resolves on origin's claude/dazzling-gauss-7l3u2b; 12743bf7 (0012, revoked) is readable via GET /commits but its branch is gone.
- **HANDOVER traps:** 48 traps enumerated (`handover_traps.py --list`). `python3 dev/audit/rounds/round12/D11/s2/handover_traps.py`: 50 paths and 4 `--flag`s checked;
  the only two unresolved (`beat_extras.sh`, `retarget.py`) are declared out-of-tree session/state files (HANDOVER.md:834, :1342; rosters name `$HPO_STATE_DIR/s14/beat_extras.sh`).
  Perturbation control: `git rm tools/audit/seat/closeout.py` -> `traps_with_dead_citation 2 -> 3`. Trap at 1463 (`--budgets` exits 0) verified live by execution.
  Traps at 1289 (`roster_edit` prints `no change`), 1450 (prepr LOCAL vs pr-contract REMOTE head, a stated design decision), 1510 (brief_lint does not read `resume.note`: no `note` read in tools/policy/brief_lint.mjs) still describe the tree.
- **Plan:** one plan file. 640 items (599 paths, 19 flags, 22 step/section references). All 22 step/section references resolve (e.g. `delivery-status-tracking.md` step 5 = its item 5;
  `fixer.md` step 15/17, `fix-review.md` step 13, `orchestrator.md` sections 0/1/9). All 19 flags resolve. The 13 dead record-section items other than the archived rosters
  are dated record (card_geometry.mjs, HARNESSES.md, tests/record_status.py deleted 2026-09-12 by #896, hypothetical `seatnotes/x.md`, `handoff/round9/fix/note.md`).

## 4. Index and generated rules

- `python3 dev/audit/rounds/round12/D11/s2/index_coverage.py`: `governance_files=51` (10 rules, 18 roles, 19 dimension briefs, 4 criteria), `orphans=0`,
  `names_in_claude_md=64`, `dangling=1` = `SEAT-BLOCK.md`, which CLAUDE.md itself declares an out-of-tree convenience copy, not policy.
  Perturbation: add dev/governance/roles/probe.md and remove judge.md -> `orphans 0 -> 1`, `dangling 1 -> 2`. policy_lint's own `index` class: 0 errors in the CI run.
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`, rc 0; perturbed source -> 2 DRIFT lines, rc 1.
