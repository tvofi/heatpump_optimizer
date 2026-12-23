Fix review: blocked 2f184224c4e1f39c8da17cb3e13f1b8dd1be2b80 rule-lost: the proposal-triage Machinery bar loses "at any severity" and its scope, and neither is stated anywhere else

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which was also main's tip.

## Blocking

1. **`dev/governance/roles/proposal-triage.md`, the Machinery paragraph, changes the rule while adding the exemption.** #4600 (`D11-k2-20`) asked only that this file, which owns the bar, also state the measurement exemption that `D11.md` and `D13.md` repeated. The rewrite moves three other things (ev/machinery-clause.txt):
   - **"at any severity" is gone.** The old text held repair of non-production code to both bars whatever its severity. After this change the phrase is in no file under `dev/governance/`, nor in `CLAUDE.md`, `dev/audit/README.md` or `dev/programme/RULINGS.md`. `RULINGS.md` records that card P2 narrowed the severity exemption, so without the phrase a high-severity repair can again be argued past the bar. That is a loosening.
   - **"A planned machinery group" became "A planned group".** Read as written, the 10% gain is now asked of every planned group, production included.
   - **The three measurement instruments are exempt from both bars.** `D11.md` and `D13.md` exempted them from the 20% bar only; the new sentence also lifts the 10% one.

   Repair: restore the old paragraph's wording and add one clause giving `scorecard.py`, `R11-PRE-ROUND-METRICS` and `R11-PRE-TOKEN-LEDGER` their exemption from the 20% bar. If a wider exemption is meant, it is a rule change and the body has to say so: it now reads "nothing in the prose" changes for a seat. The file's cap must still hold.
   Carry: R12-GOV-policy-dedup

## Notes

- Note: in-force-under-superseded: `RULINGS.md` lists seven rulings that are still in force under the heading for superseded, spent or expired ones. The "Moved to policy" lead-in is what tells a reader otherwise; it would be safer as its own heading. Carry: R12-GOV-policy-dedup
- Note: circular-citation: decision 0011's advisory-fork exemption cites `RULINGS.md` as its source, and the `RULINGS.md` entry now points back to 0011. The obligation is intact in `CLAUDE.md` and 0011; only the quoted ruling now lives in history alone. Carry: dismissed: no obligation lost, and history keeps the quote
- Note: status-line-check: #4602 also suggested a check over decision status lines, and the roster brief says "decision status lines checked". The diff corrects the lines and builds no check, and the body says so. Carry: dismissed: ADR-R12-017 refuses an agreement check in favour of citing the owner

## Removed text traced to its owner

| removed from | now stated in |
|---|---|
| steward S1, S2, S3, S4, S5, S8 | `ci-autofix.md`, `claim-files.md`, `CLAUDE.md` rules 1 and 4, `defect-root-cause.md`, `fix-review.md` step 11 |
| `CLAUDE.md` recurring-error detail | `root-cause.md`, `defect-root-cause.md` (the cost test and the audit-class exception) |
| `fixer.md`, `orchestrator.md`: rulings bind | `CLAUDE.md`, the suite and rulings list |
| `orchestrator.md`: which groups need a design | `designer.md`, opening paragraph |
| `COMMON.md`: temp root, `HPO_PLANDATA`, perturbation | `dev/audit/README.md`, the harness contract |
| `D9.md`: provisional timing | `COMMON.md` |
| criteria files: a finding names its failed statement | `COMMON.md`, "What a finding is" |
| `root-cause.md`: a detector shown to detect | `defect-root-cause.md` |
| `tests/README.md`: lease terms | `gate-scoping.md` |
| `RULINGS.md`: card P11, items folding into the round, L7, L8, corpus exclusion, raises, session grant | `orchestrator.md` sections 0 and 5, `defect-root-cause.md`, `corpus_excluded.json`, `CLAUDE.md` rule 2 with 0013, 0007 |
| decisions 0002, 0009, 0014, 0015 | the contract each now names |

The one obligation not found again is the blocking item.

## Facts re-derived

- 0007: ruleset 23698884 `main-protect-checks` holds `pull_request` and `required_status_checks`; 22628467 `main-protect` holds `deletion` and `non_fast_forward`.
- 0013: commit `5416c02241` deleted `budget-raise-gate-rerun.yml` on 2026-10-23, and `gate.py` has `--sweep`.
- 0018: #3575 was approved by tvofi at `7c1f9e3a7a` and merged as `4eea986a62`.

## Checks run at this head

- `pre-edit.sh --self-test`: 31 passed, 0 failed. `stop-selfcheck.sh --self-test`: 35 passed, 0 failed, including the row comparing its prefixes with the linter's own corpus.
- `policy_lint.mjs --budgets`: exit 0. No cap is raised; `corpus_tokens` goes down, 72206 to 71488.
- `rules_sync.mjs --check`: ok.
- `VERSION`, the manifest version, the notes heading and both claim files are untouched. The tree merges cleanly with the heads of #4888, #4890 and #4891.

## Not run

- `brief_lint.mjs` was stopped after several minutes without a result on a loaded machine.
- The finder's `dup_clusters.py`, `decision_status.py` and the hook mutants: not re-run; the body's readings stand as the author's.
- `tests/entities.py`, `tests/doc_claims.py` and the full gate: not run. pending-ci: gate

RESULT obligations_lost=1
RESULT caps_raised=0
