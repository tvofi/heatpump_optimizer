Design review: approve 4f281710fdc67ab6955f682228f8e12f40150be7

Round: 3 of 3 (`R12-DESIGN-REVIEW-READINESS`, size `L`, base `origin/main` `dab453011540f69a8214ba14bd5273252dffb8fa`).
Reviewed ref: `origin/design/r12-design-review-readiness-r3` (`4f281710fdc67ab6955f682228f8e12f40150be7`, orphan commit containing `design.md` only; live remote tip verified unmoved).
Round 2 verdict checked: `origin/design-verdict/R12-DESIGN-REVIEW-READINESS-r2:VERDICT.md` (`f3e9688eb1e6336c61cf60710884000ff87fdb9f`).
Live `origin/main` drift check: `d2a01cd32165bbf7550b5a66264aad5a76c6f3ed`; `git diff --stat dab4530115..origin/main -- tools/ .claude/ dev/governance/ .github/ .gitattributes` is empty.
Sibling designs checked: all `refs/heads/design/*` refs listed on `origin`, including `origin/design/r12-owner-process-flow-overhaul-r3` (`5c0b8f785f46952912908ba78c2cb9784db3110d`, not listed at `design.md:8`) — zero overlapping files.

## Round 2 blocking revise points (1–4)

1. Resolved (`design.md:5,16,195,204,214-216,226,231-232`): `tools/policy/agreement.mjs` requires zero edits and `(awaits tools/audit/seat/review_strength.py)` is removed. `tools/policy/policy_lint.mjs` is the sole regex extractor (`blockClassAliases()`, `cmdVerdictAliases()`, `--verdict-aliases` CLI dispatch at `tools/policy/policy_lint.mjs:8275-8310`, verified alongside `:8280-8283` at `dab4530115`). `tools/audit/seat/review_strength.py` drops `ALIASES_RE` and reads aliases via `node <ROOT>/tools/policy/policy_lint.mjs --verdict-aliases` (same single extractor as `bus.sh:724`, matching `bus.sh:475`'s `node` dependency). `VERDICT_ALIASES` has zero existing hits at `dab4530115`.
2. Resolved (`design.md:105-109,162,222,227,234`): exact `refs/heads/probe/ci-<pr>-<live[:8]>` is evaluated alone; ancestor lookup orders verified receipts by distance ascending, `FAIL` before `PASS` on ties, newest `Main:` committer time, and lexical `<anc>`, and stops immediately with `ciproxy_state = "none"` when a closer verified ancestor `FAIL` returns `FRESH-REVIEW` (rc `1`) or undecidable (rc `2`) from `--mode ciproxy-fail`. The `A` (`PASS`, d=2) -> `B` (`FAIL`, d=1) -> `C` (`ci: drop inherited claims`, live) bypass is closed and pinned in test and mutation targets.
3. Resolved (`design.md:138,140-148,225,227`): `--mode ciproxy-fail` runs `app_approve.sh --carry` first (propagating rc `2` as stop + `ciproxy_state = "none"`), then returns `FRESH-REVIEW` for any `ci:` bot commit, any `claims:` commit (including `"claims: drop the claims main already carries after the main merge"`), or any main merge (`len(parents) >= 2`). It returns `CARRY` only when `app_approve.sh --carry` passes and every commit in `<anc>..<head> --not <main>` is `"record: the delivery row for #<N>"`, preventing `fix:` deadlocks. Table rows `142-148` agree with line `138`.
4. Resolved (`design.md:71,73,222,227`): when `approval_owed` returns `why`, both `required_reds` and `unit_reds` are cleared and `SELFTESTS: hr.INTRODUCED` is re-added to both (with `red_sources[SELFTESTS] = "github"`) whenever `intro` is non-empty, matching `merge_train.py:2990-2992`. `APPROVAL-OWED` / rc `4` is qualified as absent higher-precedence `TABLE` rows (`moved`, `conflict`, `conflict-claimnotes`, `introduced`, `inherited-named`, `inherited`, `unread`, and `pending` at `review`/`train`/`merge`).

## Carries `dr-7` through `dr-12` and `dr-1` through `dr-6`

- `dr-7`: verified (`design.md:196,207,215,226-227,232`); matches `review_strength.py:126-128,1285-1296` (`REAL_EXTRA` len `9` includes `'tests-red'`; `:1294` moves to `v["raw_cls"]` so `:1296` and `win()` at `:1300-1302` do not raise `KeyError`).
- `dr-8`: verified (`design.md:74,117,123,221,227`); matches `head_ready.py:131` (row 3 `claimnotes-conflict` yields `waits=()`, row 9 `approval` yields `waits=("approval",)` at `train`/`merge`).
- `dr-9`: verified (`design.md:84,94,215,224`); matches `agy_cloud_admin_merge.py:35,70-90,124-136,139-159,186,200-201,225-226` (deletes `AGGREGATE_CHECKS`, `parse_ci_receipt`, `verify_receipt`, `check_gh_ci_coverage`, `statusCheckRollup`, `receipt_checks`, `github_non_green_covered`; routes solely through `merge_train.py classify --stage merge --ciproxy-lane --json`).
- `dr-10`: verified (`design.md:111,118,166-168,185,221,223,227`); `ci_source` specified on `TABLE` row 4 (`"ciproxy"` / `"both"` / `"github"`), and `bus.sh:224-232` skips `inherited_read` when `rc == 3` with `cause == "claimnotes-conflict"` and skips `inherited_red.py` when `rc == 1` with `ci_source == "ciproxy"`.
- `dr-11`: verified (`design.md:90,93-97,163,221,227`); `parse_ci_receipt` stays zero-I/O with `main_on_origin: bool | None = None` passed in, and `Mutation-Check` requires case-sensitive `PASS` (`\bmutation_table\.py\s+--base\s+[0-9a-f]{7,40}\s+PASS\b`).
- `dr-12`: verified (`design.md:70,131,190-192,195,214,222,225-227`); all 10 red + 3 conflict `VERDICT_ALIASES` keys enumerated and match `R11-FRICTION-RED-AT-REVIEW.md:45-48`, `R11-FRICTION-HEAD-MOVED.md:51-52`, and `R11-FRICTION-UNTAUGHT.md:25-26` (0 overlap with the 27 `VERDICT_CLASSES` entries at `dab4530115`; `'required-red'` present; 0 hits in `friction-keys.json` and `friction-families.json`). `--verdict-aliases` dispatch at `tools/policy/policy_lint.mjs:8275-8310` verified; `claimnotes_only_dirty` reads `origin/main:.gitattributes` rather than working-tree `git check-attr` (`merge_train.py:1743`); `app_approve.sh:512` and `:524` both guard empty-OID deletion bypasses.
- `dr-1` through `dr-6`: retained intact (`design.md:5,21,103,187,199,215-216,221,234`).

## Tree & contract checks (`dab4530115`)

- Verified `4f281710fdc67ab6955f682228f8e12f40150be7` is an orphan commit touching `design.md` only (zero production, `VERSION`, manifest, or `RELEASE_NOTES.md` edits).
- Verified `dev/governance/roles/fixer.md:307-310`, `tools/audit/seat/bus.sh:723,2430-2448`, `.claude/workflows/web-fix-wave.js:189-340`, `tools/policy/check-wave-script.mjs:706-750`, `tools/audit/carry_audit.py:1003,1039,1043`, `tools/audit/seat/review_packet.py:150-151,232,315,802-818,886`, `tools/audit/seat/cloud_relay.sh:288`, `tools/audit/seat/agy_cloud_dispatch.py:108`, `tools/audit/seat/ledger.py:811-830`, `tools/pr/app_approve.sh:236-259,452-465,510-527`, `dev/audit/rca/inherited_red.py:182-183`, `.gitattributes:26`, and `.github/CODEOWNERS:58,114,159`.
- PR 1 (`CODEOWNERS`-gated + 1-line `bus.sh:723` sync) and PR 2 (`after=[PR 1]`, all unowned) fit `size=L`.
- Privacy check clean: zero host-absolute paths, zero opinions, zero attribution trailers.

## Open decisions routed (still open at `approve`; rulings required before fixer dispatch per `design-review.md`)

1. `decision: owner` — `head_ready.py` row `inherited-named` remains refusing at all stages until ruled in `dev/programme/RULINGS.md`.
2. `decision: owner` — `ciproxy` receipt survival across `ci: re-record closures` (unconditional vs diff-scope-unchanged; design defaults fail-closed to unchanged).
3. `decision: owner` — graduating P835 (early `ci-red` return) after 20-dispatch shadow and P837 (carry routing) after 1-week shadow.
4. `decision: owner` — trust/signing identity required on `refs/heads/probe/ci-<pr>-<head8>` (reusing `identity-approver.pem`, dedicated `identity-ciproxy.pem`, or API pusher allowlist; design fails closed while unconfigured).
5. `decision: orchestrator` — whether the out-of-tree mint loop or `cloud_dispatch.py` host owns the 5-min `MINT-UNFIRED` alarm timer.

## Notes for the fixer (non-blocking carries)

- `Carry: R12-DESIGN-REVIEW-READINESS (item dr-13)`: `tools/audit/seat/review_strength.py` reads `VERDICT_CLASSES`/`VERDICT_CLAUSES` from `--tree`, whereas `node <ROOT>/tools/policy/policy_lint.mjs --verdict-aliases` reads `ROOT`'s `.claude/workflows/web-fix-wave.js` (`policy_lint.mjs:96`); pass `aliases=` explicitly in `review_strength.py --self-test` so temp-repo tests stay decoupled from `ROOT`. `policy_lint.mjs:8276` `parseArgs` puts `--verdict-aliases` into `flags` harmlessly alongside `:8280-8283`.
- `Carry: R12-DESIGN-REVIEW-READINESS (item dr-14)`: in `tools/audit/seat/review_carry.py --mode ciproxy-fail`, return `FRESH-REVIEW` on an empty `<anc>..<head> --not <main>` range unless `<anc> == <head>`. Note also that `origin/design/r12-owner-process-flow-overhaul-r3` (`5c0b8f785f46952912908ba78c2cb9784db3110d`) is absent from `design.md:8` (verified zero overlapping files).

Seat token count: not reported by harness.
