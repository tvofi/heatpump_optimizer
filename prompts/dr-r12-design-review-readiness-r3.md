## HPO Cloud Seat Dispatch: DESIGN-REVIEWER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/design-review.md` (adversarial review at pinned `design/<group>` head; push verdict to `refs/heads/design-verdict/<group>`).

--- SEAT ---
HPO_SEAT_KEY: role=design-reviewer group=r12-design-review-readiness-r3 model=pro
- Role/Topic: `design-reviewer` / `r12-design-review-readiness-r3`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `4f281710fdc67ab6955f682228f8e12f40150be7`
- Expected return ref(s): `refs/heads/design-verdict/r12-design-review-readiness-r3`

---

# Design Review Round 3: `R12-DESIGN-REVIEW-READINESS`

Review `origin/design/r12-design-review-readiness-r3` at SHA `4f281710fdc67ab6955f682228f8e12f40150be7` (`design.md` only) against:
- Round 2 verdict `origin/design-verdict/R12-DESIGN-REVIEW-READINESS-r2:VERDICT.md` (`f3e9688eb1e6336c61cf60710884000ff87fdb9f`),
- Base `origin/main` (`dab4530115`),
- `dev/governance/roles/design-review.md`.

## Verify ALL 4 Round 2 Blocking Revise Points Are Fixed
1. `agreement.mjs` `(awaits tools/audit/seat/review_strength.py)` dropped; `review_strength.py` reads aliases via `node tools/policy/policy_lint.mjs --verdict-aliases` (dispatch added at `tools/policy/policy_lint.mjs:8275-8310`).
2. Ancestor lookup stops and yields `ciproxy_state = "none"` upon encountering a closer verified ancestor `FAIL` even when `--mode ciproxy-fail` declines to carry it (no P834 fall-through to older `PASS`).
3. `--mode ciproxy-fail` runs `app_approve.sh --carry` first and returns `FRESH-REVIEW` for any `ci:` bot commit, `claims:` commit, or main merge — carrying only `record: the delivery row for #<N>` commits that pass `app_approve.sh --carry`.
4. `approval_owed` re-adds `SELFTESTS: hr.INTRODUCED` to both `required_reds` and `unit_reds` when `intro` is non-empty, and qualifies `APPROVAL-OWED / rc 4` as absent higher-precedence rows.

## Verify Carries `dr-7` through `dr-12` & Zero Production Edits
Verify every carry (`dr-7` `raw_cls`, `dr-8` `head_ready.py` row 3 `waits`, `dr-9` `agy_cloud_admin_merge.py` `verify_receipt` deletion, `dr-10` `ci_source` on `TABLE` row 4, `dr-11` zero-I/O `parse_ci_receipt` + explicit pass token in `Mutation-Check`, `dr-12` full `VERDICT_ALIASES` enumeration + `origin/main:.gitattributes` + `app_approve.sh:524` guard) and confirm `4f281710` touches only `design.md`.

## Output & Push
Push verdict ref `refs/heads/design-verdict/R12-DESIGN-REVIEW-READINESS-r3` containing `VERDICT.md` with exact line:
`Design review: approve 4f281710fdc67ab6955f682228f8e12f40150be7` or `Design review: revise 4f281710fdc67ab6955f682228f8e12f40150be7 <class>`.
Zero host-absolute paths, zero opinions/attribution trailers.
