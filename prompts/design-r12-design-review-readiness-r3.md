## HPO Cloud Seat Dispatch: DESIGNER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/designer.md` (architect note `design.md` at `refs/heads/design/<group>`, never production code).

--- SEAT ---
HPO_SEAT_KEY: role=designer group=r12-design-review-readiness model=pro
- Role/Topic: `designer` / `r12-design-review-readiness`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `dab453011540f69a8214ba14bd5273252dffb8fa`
- Expected return ref(s): `refs/heads/design/r12-design-review-readiness`

---

# Design Round 3: `R12-DESIGN-REVIEW-READINESS`

Revise `design.md` from Round 2 (`origin/design/r12-design-review-readiness-r2` @ `5a2e8605d5cacb04498d7b9ebdf53d4e01a0f47f`) against Round 2 verdict `origin/design-verdict/R12-DESIGN-REVIEW-READINESS-r2:VERDICT.md` (`f3e9688eb1e6336c61cf60710884000ff87fdb9f`) and base `origin/main` (`dab4530115`).

**Design-only commit**: push orphan ref `refs/heads/design/r12-design-review-readiness-r3` containing `design.md` only. Zero production edits. Zero host-absolute paths, zero opinions/attribution trailers.

## Fix ALL 4 Blocking Round 2 Revise Points (verbatim from `f3e9688eb1:VERDICT.md`)

1. **`agreement.mjs` `(awaits <path>)` on existing tracked file** (`design.md:190`; `tools/policy/agreement.mjs:690,692-693`): `review_strength.py` is already tracked in history, so `(awaits tools/audit/seat/review_strength.py)` fails `agreement.mjs` as `DEAD` on `main`'s push run after PR 1 merges. **Fix**: drop `ALIASES_RE` from `review_strength.py` and read aliases via `node tools/policy/policy_lint.mjs --verdict-aliases` (same single extractor as `bus.sh:724`, needing no `SHARED_GRAMMARS` entry), and include the `--verdict-aliases` CLI dispatch in `tools/policy/policy_lint.mjs:8275-8310`.
2. **Ancestor lookup must not fall through past a newer verified `FAIL`** (`design.md:105-107`): stop ancestor lookup and yield `ciproxy_state = "none"` upon encountering a closer verified ancestor `FAIL` even when `--mode ciproxy-fail` declines to carry it; never fall through past a newer verified `FAIL` to an older ancestor `PASS` (closes the P834 bypass).
3. **`--mode ciproxy-fail` must run `app_approve.sh --carry` first** (`design.md:136` vs `:143,146`): run `app_approve.sh --carry` first (refusing force-pushes, non-automatic merges, and branch commits) and return `FRESH-REVIEW` for any `ci:` bot commit, `claims:` commit, or main merge — carrying ONLY `record: the delivery row for #<N>` commits that pass `app_approve.sh --carry`.
4. **Preserve `SELFTESTS: hr.INTRODUCED` when `approval_owed` clears reds** (`design.md:73`; `tools/audit/seat/merge_train.py:2990-2992`): re-add `SELFTESTS: hr.INTRODUCED` to both `required_reds` and `unit_reds` when `intro` is non-empty, and qualify `yielding APPROVAL-OWED / rc 4 at all 4 stages` as absent higher-precedence rows (`moved`, `conflict`, `intro`, `ciproxy_state == "fail"`).

## Incorporate Non-Blocking Carries `dr-7` through `dr-12`
- `dr-7`: `review_strength.py:1294` keys `real` on `v["raw_cls"]` so `'tests-red'` lookup doesn't raise `KeyError`.
- `dr-8`: `head_ready.py:131` does not report `waits=("approval",)` for row 3 (`claimnotes-conflict`).
- `dr-9`: delete `verify_receipt` in `agy_cloud_admin_merge.py` and remove `receipt["checks"]` / `covered_gh` from `summary` (`:225-226`) so it delegates cleanly to `merge_train.py classify --stage merge --ciproxy-lane --json`.
- `dr-10`: specify `ci_source` on `TABLE` row 4 (`"ciproxy"` / `"both"` / `"github"`) and skip `inherited_read` in `bus.sh:224-232` when `rc == 3` with `cause == "claimnotes-conflict"`.
- `dr-11`: keep `parse_ci_receipt` zero-I/O by passing `main_on_origin: bool | None = None`, and require an explicit pass status token in `Mutation-Check`.
- `dr-12`: enumerate all 10 red + 3 conflict keys of `VERDICT_ALIASES` explicitly (confirming `required-red` is present), include `--verdict-aliases` dispatch in `policy_lint.mjs`, check `origin/main:.gitattributes` for `claimnotes_only_dirty`, and guard `app_approve.sh:524` against empty-hash deletion edge cases.

Keep existing routed `decision: owner` / `decision: orchestrator` items clearly listed in §Open decisions. Push orphan ref `refs/heads/design/r12-design-review-readiness-r3` and report the full 40-hex commit SHA.
