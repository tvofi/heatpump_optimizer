Fix review: merge a3524eab85c2df956307d90e275df9ecd1d0ac08
pending-ci: gate

Round 1 adversarial review of `R12-OWNER-STATELESS-DOCS` (`origin/handoff/r12-owner-stateless-docs` at `a3524eab85c2df956307d90e275df9ecd1d0ac08`, body commit `4bfb385c578862c5671ace8603df9493ba74d286`) from detached worktree at `a3524eab85c2df956307d90e275df9ecd1d0ac08`.

## Diff Scope and Content

- `git diff origin/main...a3524eab85c2df956307d90e275df9ecd1d0ac08 --stat` touches exactly 4 files:
  - `.claude/hooks/stop-selfcheck.sh` (4 lines changed: removes absent `docs/HANDOVER\.md|` from `POLICY_PREFIXES` and its two `docs/HANDOVER.md` / `docs/plan-2026-09-open-issues.md` self-test rows)
  - `dev/archive/handover-spent-2026-12.md` (+1143 lines: verbatim archival of spent round-10/11 chronology, retired round-10 decision refusals, closing-day traps, owed items, proposals, and figures; existing 147 files under `dev/archive/` untouched)
  - `dev/audit/intake/4239/TRIAGE.md` (+2 lines: marks `#4239` closed on `2026-12-12` / `R11-OUTSIDE-SLAB-STATE-KEPT` done, matching merged PR `#4251` `d5151a8c3a2`, with intake evidence intact)
  - `dev/programme/HANDOVER.md` (504 lines retained: durable programme state, `#201` and retired tick/roster seat contract citations removed, `#3394` designated for volatile state, three rules awaiting `R12-CLASS-CLOSE-GOV` preserved, `updated-for: df1b732a1bc45d6b2878ac481414872bb517ddec` reachable from both `HEAD` and `origin/main`)
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `*_budgets.json` untouched (`0` diffs).
- `tests/closure.py` `is_handover` matches only `dev/programme/HANDOVER.md`; `tests/closure.py select` reports `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` (`RUN tests/entities.py`).

## Mutation Proof

- Re-inserting `touches_policy 'docs/HANDOVER.md' ; st $? 0 "the handover runs it"` in `.claude/hooks/stop-selfcheck.sh` without restoring `docs/HANDOVER\.md|` in `POLICY_PREFIXES` failed `bash .claude/hooks/stop-selfcheck.sh --self-test` (`FAIL the handover runs it (got 1, wanted 0)`, `42 passed, 1 failed`, exit `2`); restored clean afterwards (`git checkout -- .claude/hooks/stop-selfcheck.sh`).

## Verification

- `bash .claude/hooks/stop-selfcheck.sh --self-test`: exit `0` (`42 passed, 0 failed`)
- `node tools/policy/policy_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`)
- `node tools/policy/policy_lint.mjs --budgets`: exit `0`
- `node tools/policy/brief_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 43 file(s)`, all acceptance fixtures `ok`)
- `python3 tests/structure.py`: exit `0` (`STRUCTURE RATCHET PASSED`)
- `python3 tests/layout.py --guard --base origin/main`: exit `0` (`layout: GUARD: 0 refusal(s) against df1b732a1bc4`)
- `python3 tools/audit/seat/ref_privacy.py --check`: exit `0` (`0 refused`)
- `python3 tools/audit/seat/tmp_paths.py --check`: exit `0` (`tmp_paths: 0 refused, 0 stale allow entries at HEAD`)
- `git merge-tree --write-tree origin/main a3524eab85c2df956307d90e275df9ecd1d0ac08`: exit `0` (`217b6f032bb61211c16205e4407e2211cee2038a`)

## Notes

Note: wording: `dev/programme/HANDOVER.md:176` retains the phrase `"through the roster seat"`, whereas lines 38-40 note that the tick and roster seats retired into the `tick-digest` and `roster-drain` beat rows. Non-blocking per `fix-review.md` C5.
Carry: dismissed: non-blocking wording note
