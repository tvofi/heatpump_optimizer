Fix review: blocked 466c209d7bbad880f294b413228b90b6304adb7b harness: --propose-cause --group matches sibling groups by resume.pr instead of landing commit, bypassing the shared-file refusal on 3 of 5 round-12 batch merges
pending-ci: gate

Round 2 delta review (`0445b7ff4aa7c3fc9e1357309b0dcae9b82a3e78..466c209d7bbad880f294b413228b90b6304adb7b`). Merge base `959b258ff49d51b2a8e3d45f9c74910b8077b85f`; clean merge-tree against `origin/main` `0bba75592750000e6ef6c349aba9be5db8cb853a`; `dev/governance/roles/` unchanged since merge base. No file under `custom_components/` changes.

## Blocking

1. **`--propose-cause --group` bypasses the shared-file guard on batch merges whose groups keep different or null `resume.pr`.** `main()` in `tools/audit/seat/loop_ledger.py:785-787` builds `landed` via `(g.get("resume") or {}).get("pr") == pr`, whereas `backfill()` (`tools/audit/seat/loop_ledger.py:556`) builds `landed` from the landing commit (`at[o] == at[name]`). On the published round-12 roster (`e75b5f13d8094d5d2b3a01c07bddf268d2e8efd4`), 3 of 5 shared landed commits carry differing or null `resume.pr`:
   - `b3809bfe1a` (`#4845`): `R12-SEAM-inputs-freshness` (`4855`), `R12-SEAM-learners-dhw` (`4845`), `R12-SEAM-actuation-release` (`4907`).
   - `451b4804ef` (`#4915`): `R12-SEAM-actuation-step` (`4914`), `R12-EVAL-REGRET-INSTALLS` (`4909`), `R12-SEAM-plan-breach-surface` (`4879`), `R12-SEAM-climate-state` (`4880`), `R12-SEAM-learners-admission-F` (`4915`), `R12-SEAM-entry-config-F` (`4915`), `R12-HARN-D15-REPLAY` (`4915`). None of `#4879`, `#4914`, `#4909`, `#4880`, `#4855`, `#4907` merged separately on `main`.
   - `0a77906484` (card batch, non-PR merge subject): `R12-SEAM-card-visual-F` (`None`), `R12-OWNER-PROCESS-FLOW-CARD` (`None`).
   - Measured live on `R12-SEAM-plan-breach-surface` (1 finding, `D6-s6-01`, `resume.note` confirms *"Own PR #4879 (b333f8f2), contained in batch A #4915"*): `loop_ledger.py --propose-cause 451b4804ef^1 451b4804ef --group R12-SEAM-plan-breach-surface` misses `R12-SEAM-actuation-step`, `R12-SEAM-learners-admission-F`, and `R12-SEAM-entry-config-F`, reading 361 lines and 74 candidates across `custom_components/heatpump_optimizer/coordinator.py`, `docs/configuration.md`, and `tests/features.py` (it returned `cause: null` only because no single PR held >50% of those 361 lines). Calling `group_cause` with commit-based `landed` refuses with 0 lines: `"another group of the same merge owns custom_components/heatpump_optimizer/coordinator.py, docs/configuration.md, tests/features.py; the lines cannot be told apart"`.
   - `dev/audit/rounds/round12/bug-causes.json` is unaffected because `backfill()` uses commit-based `landed`, and `tools/audit/seat/instruments/loop_ledger.py.md` currently documents `same resume.pr`. Still, Round 1 Finding 1 required proposing nothing where one merge fixed several groups whose lines cannot be told apart; `--propose-cause --group` is the exact command reviewers run to confirm individual bugs.
   - Asked: match `landed` in `main()` by landing commit (reusing `landing(g, merges)` against the resolved `head`, or `resume.commit` when `head` is not a PR merge subject, plus `resume.pr` when non-null if desired), add a self-test and `MUTANTS` entry for a batch merge whose sibling keeps a different or null `resume.pr`, and update `loop_ledger.py.md` to say merge commit.
   Carry: R12-OWNER-BUG-CAUSE

## Round 1 findings status

1. **Backfilled causes resting on one unrelated line:** Partially resolved. Product-first choice and `--unanimous` are deleted; `propose_cause` reads only the group's own `files`, drops `GENERATED_PREFIX` copies and `ledgermerge` ledgers, uses `diff -w` / `blame -w`, keeps `--- a/...` inside hunks out of header parsing, and refuses multi-bug groups (`bugs != 1`). `backfill()` uses commit-based `landed`. `dev/audit/rounds/round12/bug-causes.json` is rebuilt (320 rows, 1 proposal `#4867`, 319 unread). `main()`'s `--propose-cause --group` still has the `resume.pr` gap in Blocking 1 above.
2. **Shallow clone proposes wrong causes silently:** Resolved. `propose_cause` checks `git rev-parse --is-shallow-repository != "false"` and returns `refused: true` with `cause: null`; `main()` exits 2 for both `--propose-cause` and `--backfill` (verified on a `--depth 2` clone: `--backfill` exited 2 with `refused: true`).
3. **Proposal rules untested:** Resolved (add one mutant for Blocking 1). `loop_ledger.py --self-test` passed (`0 failed`, exit 0; all 75 `MUTANTS` entries enabled), `roster_lib.py --self-test` passed (`141 checks, 0 failed`), and `roster_edit.py --self-test` passed (`336 checks, 0 failed`). Five targeted `roster_lib.py` mutants (`note` dropped, `candidates` instead of `proposed.cause`, `proposed.cause` outside `candidates`, `handoff/` accepted, `rca:` file check dropped) were all killed.
4. **Older rounds' escapes owed at round 12 close:** Resolved. `close_refusal` and `injected_lines` pass round 12's own groups to `owed_bugs` while looking up rows across all loaded rounds. Re-derived against `e75b5f13d8094d5d2b3a01c07bddf268d2e8efd4` and `f35866216b9a8532dc3d6e95ff0f1c2031cbe96d`: 370 owed register rows, 0 `#` escape issues from rounds 10/11 (down from 394 at `0445b7ff`).
5. **Planted wrong cause / fixer ref accepted:** Resolved (see Note `regex-hardening`). `bug_why` requires a non-blank `note` whenever `caused_by.cause != proposed.cause` (including minority candidates and rows with no `proposed`), `_CONFIRM` rejects `handoff/`, `handoff-wip/`, `handoff-body/`, `fix/`, `main`, and `fixer:`, and `loop_ledger.py.md` states `proposed` is taken as written and not re-derived.

## Answer to owner question: `1 of 371` with `370 unread`

- **Is a round close refused on that?** Yes. Even with `dev/audit/rounds/round12/bug-causes.json` applied to the round-12 roster, `loop_ledger.py --dir <dir> --register <REGISTER-r12.json> --round 12 --require-recorded` exits 2 with **370 bug refusals**: 319 rows missing confirmed `caused_by` and 51 register rows sitting in no round-12 group (no row at all). The 1 proposal (`#4867`, `#4821` = 245 of 321 lines, `#4359` = 66, `#4799` = 7, `#4828` = 3) is unconfirmed and is not itself in `owed_bugs()` because `R12-OWNER-PROCESS-FLOW-OVERHAUL` has empty `findings`/`issues`/`fixes` and is not an escape group (that group is separately refused for group-level `unrecorded: caused_by`). Applying `bug-causes.json` does not unblock a round-12 close.
- **Who fills the causes of the groups already merged?** Never the fixer (`_CONFIRM` refuses `handoff/` and `fix/`). Only a fix reviewer (`reviewer:<verdict/, probe/ or review/ ref>@<sha>`) or a root-cause seat (`rca:<id>` naming a file under `dev/audit/rca/`) may confirm `caused_by`, and the roster seat writes the rows via `roster_edit.py set-bug` / `set-bugs`. No role contract assigns that duty yet: `BODY.md` leaves `dev/governance/roles/fix-review.md` unedited pending owner approval (`Carry: dismissed: owner approves a seat duty first`). To meet tvofi's order for the cause of every bug, tvofi must either approve adding the duty to a role contract or dispatch reviewer/RCA seats to confirm the 320 rows (running `--propose-cause --files` per bug where a group fixed multiple bugs or shared files in a batch merge, and writing a `note` wherever the confirmed cause differs from `proposed.cause`, as on `#4867` where `dev/audit/rca/r11-process-flow-shipped-defect.md` names `#4331` and `#4359` while `#4821` is part 1 of `R12-OWNER-PROCESS-FLOW-OVERHAUL`), and assign the 51 ungrouped register ids (such as `D4-s1-01` and `D4-s1-02`, cited in `R12-OWNER-PROCESS-FLOW-OVERHAUL`'s `resume.note` while `findings` is `[]`) to groups before recording them.

## Notes

- Note: regex-hardening: `_CONFIRM` in `tools/audit/seat/roster_lib.py:1119-1120` allows `..` path segments (`reviewer:verdict/../handoff/x@abcdef1` returns `None` from `bug_why`). Git forbids `..` in real ref names, so this cannot match a real branch, but disallowing `..` closes the string check.
  Carry: R12-OWNER-BUG-CAUSE
- Note: repo-root: `generated()` in `tools/audit/seat/loop_ledger.py:445` reads `GENERATED_PREFIX` from `roster_lib._ROOT / "tools/policy/policy_lint.mjs"` rather than `repo`; harmless when run from the target checkout, wrong if `--repo` points at another tree.
  Carry: R12-OWNER-BUG-CAUSE
- Note: generated-scope: `generated()` excludes `GENERATED_PREFIX` (`.cursor/rules/`, `.claude/rules/`, `.agents/skills/`) and `ledgermerge` attributes, not other generated artifacts such as `tests/closures.json`, `tools/ci/selftest_closures.json`, `translations/*.json`, or `docs/img/card/pages.json`. None affects `#4867` (all 321 lines sit in `heatpump-optimizer-card.js`, `tests/card_browser.mjs`, `docs/dashboard-card.md`, `README.md`).
  Carry: R12-OWNER-BUG-CAUSE
- Note: owner-duty: No role contract yet requires a reviewer or root-cause seat to confirm the 319 unconfirmed rows or assign the 51 ungrouped register ids (see section above); `D4-s1-01` and `D4-s1-02` appear ungrouped despite `R12-OWNER-PROCESS-FLOW-OVERHAUL`'s `resume.note`.
  Carry: R12-OWNER-BUG-CAUSE

## Verified

- Backfill reproduction: `--roster-ref e75b5f13d8094d5d2b3a01c07bddf268d2e8efd4 --register-ref f35866216b9a8532dc3d6e95ff0f1c2031cbe96d --tip bb113e71a625d0147772f1ef50977e09192b802e --backfill 12 --seed dev/audit/rounds/round12/bug-causes.json` matches `dev/audit/rounds/round12/bug-causes.json` byte for byte. Without `--seed`: 63 groups, 319 rows (the extra row is `#4867` on `R12-OWNER-PROCESS-FLOW-OVERHAUL`).
- Row provenance: all 319 non-`#4867` rows exist in `REGISTER-r12.json` as `verified` or `weakened` `bug` rows with matching `dimension`, `found_by`, and `owned_by`; all 64 groups exist on the published round-12 roster.
- Figures: without rows, `370` owed, `injected 0 of 370 (unread 370)`, exit 2 (`370` bug refusals, `0` `#` escapes, plus unrelated `R12-OWNER-PROCESS-FLOW-OVERHAUL unrecorded: caused_by`). With rows applied, `371` (`370` register + `#4867`), `injected 1 of 371 (confirmed 0, proposed-unconfirmed 1; original 0, external 0, unread 370)`, every dimension D0-D17 is `0`, `no-dimension` is `1 of 1`, exit 2 (`370` bug refusals: `51` no cause row + `319` missing `caused_by`).
- Null control on `#4924`: `--propose-cause 4fe49cec1b^1 4fe49cec1b --group R12-GOV-inherited-red` returns `cause: null`, `lines: 39`, no proposal.
- `#4867` breakdown: `heatpump-optimizer-card.js` 292 lines (131 spans), `tests/card_browser.mjs` 14 (14), `docs/dashboard-card.md` 12 (8), `README.md` 3 (1); total 321 (`#4821`: 245, `#4359`: 66, `#4799`: 7, `#4828`: 3). `#4821` is `Merge pull request #4821 from tvofi/fix/r12-owner-process-flow-overhaul-p1`.
- Self-tests and mutants: `loop_ledger.py --self-test` 0 failed (exit 0), `roster_lib.py --self-test` 141 checks 0 failed, `roster_edit.py --self-test` 336 checks 0 failed; 5 targeted `roster_lib.py` mutants killed.
- Guardrails: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `custom_components/`, claim files, and `*_budgets.json` untouched; `dev/audit/` is inert by prefix in `tests/closure.py`; `ref_privacy.py body-lines` returned exit 0 on the full branch diff.
- Architecture and simplicity: the delta removes `--unanimous` and the product-first branch, reuses `GENERATED_PREFIX` and `.gitattributes` `ledgermerge`, and adds no per-row special case. Combination matrix: not reached (no `custom_components/` change).

## Not checked

- `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/plan_view.py`, `tests/card.mjs` (gate runs them; `entities.py` exceeded 100 s in round 1).
- Live CI check-runs and red history.
- `seat_comms.sh` was absent in this environment, so no comms heartbeat/init/done ref was pushed.

RESULT batch-merges-bypassing-pr-landed=3/5
RESULT backfill-byte-identical=true (320 rows, 1 proposed, 319 unread)
RESULT close-refusals-round12=370 (51 no row, 319 missing caused_by)
RESULT roster-lib-targeted-killed=5/5
