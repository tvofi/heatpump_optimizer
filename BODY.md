Implements PR 2 of `R12-DESIGN-REVIEW-READINESS` (design `4f281710fdc6`, verdict `0e661e37939d` carries `dr-13` and `dr-14`, unlocked by PR 1 `#4822`) and the locked rulings recorded in `dev/programme/RULINGS.md` (2026-12-22T01:26Z), including R2 fixes (review of `0d17077402`), R2b (`shards.py --self-test` `#3902`), and R2c (`bus.sh` and `cloud_relay.sh` self-test regressions on `d9dc61c71f`):

- `tools/audit/seat/head_ready.py`: zero-I/O `parse_ci_receipt(..., main_on_origin=None)` (duplicate header rejection scoped to the header block stopping at blank line or `## `, `Selftest-Status: FAIL` exclusion, `non-gate-only` check applied to both legacy and new-format `Gate-Checks`, non-empty `Failed-Checks` rejected on `Gate-Status: PASS`, anchored `MUTATION_PASS_RE` with `.match()` per `dr-11`, `main_on_origin is True` required on all `PASS` receipts via `UNCONFIRMED_MAIN_REASON`, P844 `VERSION` check with claims); 10-row `TABLE` adding `conflict-claimnotes` (`waits=()`, `dr-8`), `inherited-named` auto-waive at `review` and `verdict` via `WAIVE` sentinel preserving `inherited`, `unread`, `pending`, and `approval` precedence while refusing at `train` and `merge`, `ci_source` on rows 4 and 10 (`dr-10`), `reds_detail`, `gating_set`, and `verdict_payload`; self-test fixtures use `"tests / fast"` (`shards.py` `#3902`).
- `tools/pr/app_approve.sh`: add `tests/closures_recorded` to `ci: re-record closures`, permit rewrites only for `tests/closures_recorded` under that subject while keeping `tests/mutation_ledger` strictly add-only at both the bot exclusion loop and end-state bot match (`:555`), expand `.gitattributes` globs at `origin/main`, and enforce non-empty OID checks on both equality skips (`dr-12`).
- `tools/audit/seat/review_carry.py`: add `--mode ciproxy` (fail-closed `closure.py` scope subset check excluding `tests/closures.json` when not already in the ancestor three-dot diff so real `tests/closure.py` does not collapse both revisions to `mode: "full"`, plus P844 `VERSION` check with claims, self-test stub updated and real-`tests/closure.py` regressions added) and `--mode ciproxy-fail` (`app_approve.sh --carry` first, `FRESH-REVIEW` on empty `<anc>..<head> --not <main>` unless `<anc> == <head>` per `dr-14`, refusing merges, `ci:`, `claims:`, and non-delivery-row commits).
- `tools/audit/seat/merge_train.py`: dedicated `$HPO_IDENTITY_DIR/identity-ciproxy.pem` signature verification requiring strictly one `bus-signature:` trailer (fail-closed when missing, duplicated, or invalid), `origin/<base>:.gitattributes` claimnotes-only dirty check with last-match-wins `merge=`/`-merge`/`!merge` overrides (`dr-12`), `touched is None` failing closed to `invalid` on `PASS` receipts (leaving `FAIL` veto intact), `Golden-Ref` commit existence and `origin/main` ancestry required when `pr_has_claims` and `Golden-Ref != Main`, `Main` commit existence checked before `merge-base --is-ancestor`, exact-head and ancestor probe stopping on closer non-carried verified `FAIL` with `FAIL`-before-`PASS` ties, single-gathering `readiness_facts`, `SELFTESTS` preserved on `approval_owed` when `intro` is non-empty, `HPO_IGNORE_CIPROXY=1` bypass (`dr-4`), `classify --ciproxy-lane --json`, and `admit`/`admit_add` readiness enforcement.
- `tools/audit/seat/bus.sh`: JSON `review_gate` and `post_verdict` parsing (stderr captured separately from JSON stdout via `mktemp`; newline-delimited fields avoiding `IFS=$'\t'` collapse; empty `bus: ` line suppressed on `rc 4`; R2c omits `(github)` suffix in `review_gate()` to match `post_verdict()` while keeping `(ciproxy)` and `(both)`), `inherited_read` skipped on `claimnotes-conflict` and `ci_source=ciproxy` (`dr-10`), `mechanical_block` reading `policy_lint.mjs --verdict-aliases` (fail-closed rc `1`), P833 `MINT-REFUSED`, P837 `carry-shadow.jsonl`, P847 `mint-events.jsonl`, and `mint-check` delegation.
- `tools/audit/seat/cloud_relay.sh`: switch pending-CI check at `:288` to `--stage train --json`, capturing stderr separately from JSON stdout; R2c replaces `printf`-escaped JSON in `self_test()` `clstub` with a heredoc using single-quoted `printf` payloads so `/bin/sh` emits valid JSON.
- `tools/audit/seat/agy_cloud_admin_merge.py`: remove duplicate receipt and rollup logic and delegate exclusively to `merge_train.py classify --stage merge --ciproxy-lane --json` (`dr-9`).
- `tools/audit/seat/agy_cloud_dispatch.py`: update `QUEUE_README` with extended `CI-RECEIPT.md` headers and `bus-signature:`.
- `tools/audit/seat/review_packet.py`: add `VERDICT_SIGNALS`, `check-runs` pagination raising `Unavailable` on non-dict pages, `ensure_commit_fetched` before `carry_audit.py --extra-ref`, and remove dead `"hot-file" not in []` tautology in `_self_test()`.
- `tools/audit/seat/review_strength.py`: load aliases via `policy_lint.mjs --verdict-aliases` (dropping `ALIASES_RE`), keep `REAL_EXTRA` frozen (`len == 9`), key `_self_test_guardrail` on `raw_cls` (`dr-7`), and pass explicit `aliases=` in `--self-test` (`dr-13`).
- `tools/audit/seat/ledger.py`: surface `ciproxy` reds without masking GitHub `gate race` notes (`dr-3`).
- `tools/audit/seat/owner_only.py`: register `identity-ciproxy.pem` in `IDENTITY_FILES` (key file itself is not created in-repo).
- `tools/audit/seat/orchestrator_tick.py`: add 5-min `MINT-UNFIRED` alert pass over `mint-events.jsonl` and update fixtures for `inherited-named` waiver and full `gate_required` contexts.

No `CODEOWNERS`, `*_budgets.json`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/*_claimed_drift.txt`, `tools/policy/agreement.mjs`, or `tools/audit/seat/cloud_dispatch.py` files are modified.

Post-merge follow-ups tracked under `dev/programme/RULINGS.md` (`2026-12-22T01:26Z`; `R12-DESIGN-REVIEW-READINESS` is a round-12 design group not yet listed in the round-11 roster `origin/handoff/audit-r11-roster`):
- P835 20-dispatch shadow verification: out-of-tree launcher/beat poll records `$S/early-return-shadow.jsonl`; `tools/audit/seat/cloud_dispatch.py:325` remains untouched until post-shadow owner graduation.
- P837 1-week carry-shadow review: `tools/audit/seat/bus.sh` appends `$S/carry-shadow.jsonl`; file-disjointness carry remains refused.
- Local key provisioning: dedicated `$HPO_IDENTITY_DIR/identity-ciproxy.pem` is provisioned out-of-repo after PR 2 merges; the code fails closed while absent.

Self-test results (R2c commit `4cb135132d` over `d9dc61c71f`, local macOS):
- `tools/audit/seat/bus.sh --self-test`: all `R11` (including line 249 remerge), `dr-10`, `P833`, `P837`, `P838`, and `P847` checks passed; local macOS hit the 1200s `BOUND` inside `adopt` and showed the 3 pre-existing macOS/env failures (APFS case-collision in `push-verdict`, `HPO_SEAT_GEN` lines 19-20).
- `tools/audit/seat/cloud_relay.sh --self-test`: `586 checks, 1 failed` (both `HELD-PENDING-CI` and `HELD-PENDING-CI-RED` passed; the 1 local macOS failure is untouched `carry_fold_arm` line 2633 using GNU `date -u -d` on BSD macOS).
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc `0`, zero growth across every metric).
- `bash -n tools/audit/seat/bus.sh tools/audit/seat/cloud_relay.sh`: rc `0`.
- Prior R2/R2b/R1 passing results unchanged: `shards.py --self-test` (`28 checks, 0 failed`), `head_ready.py --self-test` (`23 checks, 0 failed`), `review_carry.py --self-test` (`49 checks, 0 failed`), `merge_train.py --self-test` (`960 checks, 0 failed`), `review_packet.py --self-test` (`150 checks, 0 failed`), `agy_cloud_admin_merge.py --self-test` (`21 checks, 0 failed`), `app_approve.sh --self-test` (`365 checks, 0 failed`), `agy_cloud_dispatch.py --self-test` (`31 checks, 0 failed`), `review_strength.py --self-test` (`148 checks, 0 failed`), `ledger.py --self-test` (`134 checks, 0 failed`), `orchestrator_tick.py --self-test` (`425 checks, 0 failed`), `owner_only.py --self-test` (`ok (with mutants)`), `check-wave-script.mjs` (`310 passed, 0 failed`), `policy_lint.mjs --verdict-aliases` (13 canonical keys), `agreement.mjs` (`divergent=0 unregistered=0 dead=0`).

## Head

`4cb135132d81e971bb1ee6b6901f3c99e7d59a5e` adds the R2c surgical fixes (`bus.sh:224` and `cloud_relay.sh:1618`) on top of `d9dc61c71f5c5b442dc72deb9f46cd30835643e5`.

## Mutation proof

R2 new guards (9/9 killed in isolated temp copies with passing baselines):
- `review_carry.py` (1/1): pass raw `files_new` including `tests/closures.json` into `_closure_plan_at` (Blocking #1).
- `head_ready.py` (4/4): skip `non-gate-only` on new-format `Gate-Checks`; ignore `Failed-Checks` on `Gate-Status: PASS`; revert `MUTATION_PASS_RE` + `.match()` to unanchored `.search()`; accept `main_on_origin=None` without claims (Blocking #3).
- `merge_train.py` (4/4): allow `touched is None` on `PASS`; skip `Golden-Ref` ancestry check with off-origin `VERSION` matching live `origin/main` (Blocking #2); accept duplicate `bus-signature:`; ignore `-merge` override in `.gitattributes`.

R1 baseline guards (26/26 killed in isolated temp copies with passing baselines; PR 1 `carry_audit.py` `extra_ref` mutants already landed in `#4822`):
- `head_ready.py` (5/5): flip P834 precedence; `inherited-named` returns `READY` instead of `WAIVE`; `inherited-named` waives at `train`; `dr-8` `claimnotes-conflict` returns `waits=("approval",)`; `dr-11` `Mutation-Check` accepts missing `PASS`.
- `review_carry.py` (3/3): allow `claims:` in `--mode ciproxy-fail`; `dr-14` empty range carries in `--mode ciproxy-fail`; bypass `app_approve_carry` for `fix:` in `--mode ciproxy-fail`.
- `review_strength.py` (1/1): `dr-7` drop `raw_cls` keying in `_self_test_guardrail`.
- `merge_train.py` (7/7): clear `SELFTESTS` on `approval_owed`; fall back past exact-head `invalid` receipt; `dr-4` ignore `HPO_IGNORE_CIPROXY=1`; `dr-12` read working-tree `.gitattributes`; fall through past closer non-carried ancestor `FAIL`; drop `ciproxy` signature check; skip missing `identity-ciproxy.pem` refusal.
- `bus.sh` (3/3): `dr-10` run `inherited_read` on `claimnotes-conflict`; `dr-10` run `inherited_read` on `ci_source=ciproxy`; drop `introduced-red` from `MECHANICAL_CLASSES`.
- `app_approve.sh` (5/5): `dr-12` restore empty-OID bypass at `:512`; `dr-12` restore empty-OID bypass at `:524`; exact match only at `:555`; allow `tests/mutation_ledger` dir match at `:555` (with `merge=ledgermerge`); allow `tests/mutation_ledger` rewrite at `:458`.
- `cloud_relay.sh` (1/1): switch `:288` from `--stage train` to `--stage verdict`.
- `agy_cloud_admin_merge.py` (1/1): drop `ci_source == 'ciproxy'` guard.

## Null control

With zero `probe/ci-*` refs or `HPO_IGNORE_CIPROXY=1`, `head_ready.py` and `merge_train.py` behave identically to the GitHub-only baseline. Valid signed receipts with confirmed `origin/main` ancestry and empty `touched` pass, and `FAIL` receipts keep their veto even when `touched is None`. Unmodified `origin/main` refuses `inherited-named` at every stage and does not read `probe/ci-*` receipts.

## Figures

none

## Red checks

- `governance / instrument-self-tests` (on `d9dc61c71f`, job `157566465879`): two regressions introduced by this branch — `bus.sh:224` (`review_gate()` appended `(github)` instead of matching `post_verdict()`'s omission of `(github)`, breaking the R11 inherited-red check) and `cloud_relay.sh:1618` (`printf` unescaped `\"` in `self_test()` `clstub`, producing invalid JSON for `HELD-PENDING-CI` and `HELD-PENDING-CI-RED`). Process state: `(b)`. Cheaper detector: running `bus.sh --self-test` and `cloud_relay.sh --self-test` locally before push (`0s` recurring standing cost). Both are fixed in R2c (`4cb135132d`).

## Forward-carry

- `dev/programme/RULINGS.md`: interim rule keeps ciproxy self-test leg excluded (P810, P848). Carry: dismissed: interim rule keeps ciproxy self-test leg excluded

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
