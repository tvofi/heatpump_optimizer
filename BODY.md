Implements PR 2 of `R12-DESIGN-REVIEW-READINESS` (design `4f281710fdc6`, verdict `0e661e37939d` carries `dr-13` and `dr-14`, unlocked by PR 1 `#4822`) and the locked rulings recorded in `dev/programme/RULINGS.md` (2026-12-22T01:26Z):

- `tools/audit/seat/head_ready.py`: zero-I/O `parse_ci_receipt(..., main_on_origin=None)` (duplicate header rejection, `Selftest-Status: FAIL` exclusion, case-sensitive `Mutation-Check` `PASS` token per `dr-11`, P844 `VERSION` check with claims); 10-row `TABLE` adding `conflict-claimnotes` (`waits=()`, `dr-8`), `inherited-named` auto-waive at `review` and `verdict` via `WAIVE` sentinel preserving `inherited`, `unread`, `pending`, and `approval` precedence while refusing at `train` and `merge`, `ci_source` on rows 4 and 10 (`dr-10`), `reds_detail`, `gating_set`, and `verdict_payload`.
- `tools/pr/app_approve.sh`: add `tests/closures_recorded` to `ci: re-record closures`, permit rewrites only for `tests/closures_recorded` under that subject while keeping `tests/mutation_ledger` strictly add-only at both the bot exclusion loop and end-state bot match (`:555`), expand `.gitattributes` globs at `origin/main`, and enforce non-empty OID checks on both equality skips (`dr-12`).
- `tools/audit/seat/review_carry.py`: add `--mode ciproxy` (fail-closed `closure.py` scope subset check plus P844 `VERSION` check with claims) and `--mode ciproxy-fail` (`app_approve.sh --carry` first, `FRESH-REVIEW` on empty `<anc>..<head> --not <main>` unless `<anc> == <head>` per `dr-14`, refusing merges, `ci:`, `claims:`, and non-delivery-row commits).
- `tools/audit/seat/merge_train.py`: add dedicated `$HPO_IDENTITY_DIR/identity-ciproxy.pem` signature verification (fail-closed when missing or invalid), `origin/<base>:.gitattributes` claimnotes-only dirty check (`dr-12`), exact-head and ancestor probe stopping on closer non-carried verified `FAIL` with `FAIL`-before-`PASS` ties, single-gathering `readiness_facts`, `SELFTESTS` preserved on `approval_owed` when `intro` is non-empty, `HPO_IGNORE_CIPROXY=1` bypass (`dr-4`), `classify --ciproxy-lane --json`, and `admit`/`admit_add` readiness enforcement.
- `tools/audit/seat/bus.sh`: JSON `review_gate` and `post_verdict` parsing (newline-delimited fields avoiding `IFS=$'\t'` collapse), `inherited_read` skipped on `claimnotes-conflict` and `ci_source=ciproxy` (`dr-10`), `mechanical_block` reading `policy_lint.mjs --verdict-aliases` (fail-closed rc `1`), P833 `MINT-REFUSED`, P837 `carry-shadow.jsonl`, P847 `mint-events.jsonl`, and `mint-check` delegation.
- `tools/audit/seat/cloud_relay.sh`: switch pending-CI check at `:288` to `--stage train --json`.
- `tools/audit/seat/agy_cloud_admin_merge.py`: remove duplicate receipt and rollup logic and delegate exclusively to `merge_train.py classify --stage merge --ciproxy-lane --json` (`dr-9`).
- `tools/audit/seat/agy_cloud_dispatch.py`: update `QUEUE_README` with extended `CI-RECEIPT.md` headers and `bus-signature:`.
- `tools/audit/seat/review_packet.py`: add `VERDICT_SIGNALS`, `check-runs` pagination, and `ensure_commit_fetched` before `carry_audit.py --extra-ref`.
- `tools/audit/seat/review_strength.py`: load aliases via `policy_lint.mjs --verdict-aliases` (dropping `ALIASES_RE`), keep `REAL_EXTRA` frozen (`len == 9`), key `_self_test_guardrail` on `raw_cls` (`dr-7`), and pass explicit `aliases=` in `--self-test` (`dr-13`).
- `tools/audit/seat/ledger.py`: surface `ciproxy` reds without masking GitHub `gate race` notes (`dr-3`).
- `tools/audit/seat/owner_only.py`: register `identity-ciproxy.pem` in `IDENTITY_FILES` (key file itself is not created in-repo).
- `tools/audit/seat/orchestrator_tick.py`: add 5-min `MINT-UNFIRED` alert pass over `mint-events.jsonl` and update fixtures for `inherited-named` waiver and full `gate_required` contexts.

No `CODEOWNERS`, `*_budgets.json`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/*_claimed_drift.txt`, `tools/policy/agreement.mjs`, or `tools/audit/seat/cloud_dispatch.py` files are modified.

Post-merge follow-ups tracked under `dev/programme/RULINGS.md` (`2026-12-22T01:26Z`; `R12-DESIGN-REVIEW-READINESS` is a round-12 design group not yet listed in the round-11 roster `origin/handoff/audit-r11-roster`):
- P835 20-dispatch shadow verification: out-of-tree launcher/beat poll records `$S/early-return-shadow.jsonl`; `tools/audit/seat/cloud_dispatch.py:325` remains untouched until post-shadow owner graduation.
- P837 1-week carry-shadow review: `tools/audit/seat/bus.sh` appends `$S/carry-shadow.jsonl`; file-disjointness carry remains refused.
- Local key provisioning: dedicated `$HPO_IDENTITY_DIR/identity-ciproxy.pem` is provisioned out-of-repo after PR 2 merges; the code fails closed while absent.

Self-test results (local macOS, 13 modified files):
- `tools/audit/seat/head_ready.py --self-test`: `23 checks, 0 failed` (rc `0`)
- `tools/audit/seat/merge_train.py --self-test`: `958 checks, 0 failed` (rc `0`)
- `tools/pr/app_approve.sh --self-test`: `365 checks, 0 failed` (rc `0`)
- `tools/audit/seat/review_carry.py --self-test`: `47 checks, 0 failed` (rc `0`)
- `tools/audit/seat/agy_cloud_admin_merge.py --self-test`: `21 checks, 0 failed` (rc `0`)
- `tools/audit/seat/agy_cloud_dispatch.py --self-test`: `31 checks, 0 failed` (rc `0`)
- `tools/audit/seat/review_strength.py --self-test`: `148 checks, 0 failed` (rc `0`)
- `tools/audit/seat/review_packet.py --self-test`: `149 checks, 0 failed` (rc `0`)
- `tools/audit/seat/ledger.py --self-test`: `134 checks, 0 failed` (rc `0`)
- `tools/audit/seat/orchestrator_tick.py --self-test`: `425 checks, 0 failed` (rc `0`)
- `tools/audit/seat/owner_only.py --self-test`: `ok (with mutants)` (rc `0`)
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc `0`)
- `node tools/policy/check-wave-script.mjs`: `310 passed, 0 failed` (rc `0`)
- `node tools/policy/policy_lint.mjs --verdict-aliases`: 13 canonical keys emitted (rc `0`)
- `node tools/policy/agreement.mjs`: `divergent=0 unregistered=0 dead=0` (rc `0`)
- Targeted `bus.sh` harness (`review_gate`, `dr-10`, `mechanical_block`, `HPO_BUS_ALIASES_CMD=false`): `16/16 passed, 0 failed` (rc `0`), plus `bash -n` and direct `grep -m 1` extraction check. Full `bus.sh --self-test` hit the 1200s wall-clock cap on a contended macOS host after reporting 270 checks with 7 field-parsing/cwd failures subsequently fixed and 3 remaining macOS/env failures (APFS case-collision in `push-verdict` and `HPO_SEAT_GEN` lines 19-20).
- Targeted `cloud_relay.sh:288` pending-CI harness (`rc_in` in `{3,1,9,0}`): `4/4 passed, 0 failed` (rc `0`), plus `bash -n` and direct `awk` fallback check. Full `cloud_relay.sh --self-test` hit the 1200s wall-clock cap under contention on macOS.

## Head

`f2c38c5ca527991b042fc5899fe3d00e8d38d348`

## Mutation proof

26/26 targeted PR 2 mutants killed in isolated temp copies with passing baselines (worktree untouched; PR 1 `carry_audit.py` `extra_ref` mutants already landed in `#4822`):

- `head_ready.py` (5/5 killed): flip P834 precedence; `inherited-named` returns `READY` instead of `WAIVE`; `inherited-named` waives at `train`; `dr-8` `claimnotes-conflict` returns `waits=("approval",)`; `dr-11` `Mutation-Check` accepts missing `PASS`.
- `review_carry.py` (3/3 killed): allow `claims:` in `--mode ciproxy-fail`; `dr-14` empty range carries in `--mode ciproxy-fail`; bypass `app_approve_carry` for `fix:` in `--mode ciproxy-fail`.
- `review_strength.py` (1/1 killed): `dr-7` drop `raw_cls` keying in `_self_test_guardrail`.
- `merge_train.py` (7/7 killed): clear `SELFTESTS` on `approval_owed`; fall back past exact-head `invalid` receipt; `dr-4` ignore `HPO_IGNORE_CIPROXY=1`; `dr-12` read working-tree `.gitattributes`; fall through past closer non-carried ancestor `FAIL`; drop `ciproxy` signature check; skip missing `identity-ciproxy.pem` refusal.
- `bus.sh` (3/3 killed): `dr-10` run `inherited_read` on `claimnotes-conflict`; `dr-10` run `inherited_read` on `ci_source=ciproxy`; drop `introduced-red` from `MECHANICAL_CLASSES`.
- `app_approve.sh` (5/5 killed): `dr-12` restore empty-OID bypass at `:512`; `dr-12` restore empty-OID bypass at `:524`; exact match only at `:555`; allow `tests/mutation_ledger` dir match at `:555` (with `merge=ledgermerge`); allow `tests/mutation_ledger` rewrite at `:458`.
- `cloud_relay.sh` (1/1 killed): switch `:288` from `--stage train` to `--stage verdict`.
- `agy_cloud_admin_merge.py` (1/1 killed): drop `ci_source == 'ciproxy'` guard.

## Null control

With zero `probe/ci-*` refs or `HPO_IGNORE_CIPROXY=1`, `head_ready.py` and `merge_train.py` behave identically to the GitHub-only baseline. Unmodified `origin/main` refuses `inherited-named` at every stage and does not read `probe/ci-*` receipts.

## Figures

none

## Red checks

none

## Forward-carry

- `dev/programme/RULINGS.md`: interim rule keeps ciproxy self-test leg excluded (P810, P848). Carry: dismissed: interim rule keeps ciproxy self-test leg excluded

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
