# Design (r2): `R12-DESIGN-REVIEW-READINESS` (P810, P833–P838, P847)

- **Revision**: Round 2 of 3, addressing every revise point (`1`–`8`) and carry (`dr-1`–`dr-6`) from `origin/design-verdict/R12-DESIGN-REVIEW-READINESS:VERDICT.md` (`ec550d2215`, identical to `744edda57c:verdict.md`) against Round 1 `origin/design/r12-design-review-readiness:design.md` (`4a03f40f0569dc33dd8c814ded44de4fc16c4a33`).
- **Base SHA (`origin/main`)**: `31b63d0796` (Round 1 read `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`; `git diff --stat 80bd02f88e..31b63d0796` touches only `custom_components/`, `docs/dashboard-card.md`, `tests/`, and `tools/ci/selftest_closures.json` — zero overlap with files here). No predecessor handoff (`after=[]`, `size=L`, `gates_finders=false`, `source=proposal-triage`).
- **Scope**: design only; no production, `VERSION`, manifest, or `RELEASE_NOTES.md` edits. `dev/governance/rules/ci-autofix.md:79` (`.github/CODEOWNERS:57`) is **out of scope** (belongs to P840/P843, `R12-INSTR-PREPR-SIMPLIFY`; carry `dr-5`).
- **Inputs read**: `dev/programme/triage/r11-roundend.md` (P810, P833–P838, P843–P844, P847–P848), `dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md`, `dev/audit/rca/r11-tests-red-at-review.md`, `dev/audit/rca/R11-FRICTION-HEAD-MOVED.md`, `dev/audit/rca/R11-FRICTION-UNTAUGHT.md`, `dev/governance/roles/designer.md`, `dev/governance/roles/design-review.md`, `dev/governance/dimensions/D7.md`, `tests/seam_map.json`, `.github/CODEOWNERS`, `.gitattributes`, and every cited module at `31b63d0796`.
- **Card L5 counts** (from Round 1 at `80bd02f88e`, unchanged at `31b63d0796`): `merge_train.py` 17, `bus.sh` 10, `cloud_relay.sh` 8, `review_packet.py` 5, `.claude/workflows/web-fix-wave.js` 4 (all ≥4: simplify/redirect to pure owners, no patches); `review_strength.py` 3, `head_ready.py` 2, `review_carry.py` 1, `agy_cloud_admin_merge.py` 1, `tools/pr/app_approve.sh` 0.
- **Sibling designs**: `design/r12-seam-test-gates`, `design/r12-eval-regret-installs`, `design/R12-NZONE-PHYSICS`, `design/design-r12-seam-entity-metadata`, `design/r12-seam-actuation-release-r2`, `design/r12-seam-inputs-freshness-r3`, `design/r12-seam-solver-objective` — zero overlapping files (`R12-INSTR-PREPR-SIMPLIFY` and `R12-INSTR-OWED-LINES` have no open `design/*` ref).

## 1. Owning seams (one owner per concern)

| Concern | Single owner | Callers (no duplicated logic) |
|---|---|---|
| Readiness decision, `TABLE` precedence, `parse_ci_receipt`, verdict JSON schema | `tools/audit/seat/head_ready.py` (pure, zero I/O) | `merge_train.py` (`Train.readiness_facts` gathers once, no `stage` arg), `bus.sh`, `merge_pr.sh`, `cloud_relay.sh`, `review_packet.py`, `agy_cloud_admin_merge.py`, `orchestrator_tick.py`, `ledger.py` |
| Bot-commit & ancestor carry predicate (`verdict`, `ciproxy`, `ciproxy-fail`) | `tools/pr/app_approve.sh` (`bot_author`, `bot_paths`, `--carry`) + `tools/audit/seat/review_carry.py` (`--mode`) | `merge_train.py` (`readiness_facts`, `admit`, `admit_add`), `bus.sh`, `agy_cloud_admin_merge.py` |
| Verdict block-class vocabulary, clauses & aliases | `.claude/workflows/web-fix-wave.js` (`VERDICT_CLASSES`, `VERDICT_CLAUSES`, `VERDICT_ALIASES`) | `tools/policy/policy_lint.mjs` (`blockClassAliases`, `--verdict-aliases`), `tools/policy/check-wave-script.mjs`, `tools/audit/seat/bus.sh` (`mechanical_block`), `tools/audit/seat/review_strength.py` (`ALIASES_RE`), `tools/policy/agreement.mjs` (`SHARED_GRAMMARS`) |
| Carry-file destination lookup | `tools/audit/carry_audit.py` (`load_dests`, `--extra-ref`) | `tools/audit/seat/review_packet.py` |

No two modules decide readiness, parse `CI-RECEIPT.md`, or evaluate bot survival independently. `tools/audit/seat/head_ready.py` is extended, not replaced.

## 2. Re-measured Round 12 baseline (carry `dr-1` fixed)

`dev/audit/rca/r11-friction-families/perpr-A.tsv` and `perpr-B.tsv` have **no header row** (verified at `31b63d0796`): line 1 of `perpr-A.tsv` is `#3451` (6 merge, 1 `introduced-red`, 1 `ci-red`), and line 1 of `perpr-B.tsv` is `#4290` (1 merge). Rows 3–6 preserve Round 1's live GitHub API snapshot (`merged_at >= 2026-12-18T00:00:00Z`, `hpo-approver[bot]` comments matching `^Fix review: (merge|blocked) <40-hex>`):

| Window | Verdicts (merge / blocked) | Block share | CI-red share of blocks | Conflict share of blocks | Latency measure |
|---|---:|---:|---:|---:|---|
| R11 Window A (`perpr-A.tsv`, 565 PRs, `v10.0.0..3a8d14d2e8`) | 1027 (642 / 385) | 37.5% | 114 / 385 (29.6%) | 21 / 385 (5.5%) | 51.0 min median reviewer turn (`red-timing.txt`, n=114; in-flight conclusion after dispatch median 22.8 min, n=65; known-red 35: `tests / mutation` 17, other units 18; no-failed 14) |
| R11 Window B (`perpr-B.tsv`, 54 PRs, `v10.4.10..82fd691f54`) | 39 (18 / 21) | 53.8% | 0 / 21 (0.0%) | 0 / 21 (0.0%) | not re-timed in `red-timing.txt` |
| Merged ≥ `2026-12-18T00:00Z`, verdict < `2026-12-19T15:00Z` | 21 (7 / 14) | 66.7% | 0 / 14 (0.0%) | 1 / 14 (7.1%) | 198.2 min median head-committer → verdict (range 51.5–1228.5 m) |
| Verdict ≥ `2026-12-19T15:00Z` (post-triage) | 26 (19 / 7) | 26.9% | 0 / 7 (0.0%) | 0 / 7 (0.0%) | 144.7 min median head-committer → verdict (range 44.0–627.8 m) |
| Merged ≥ `2026-12-21T00:00Z` (closeout + R12 start) | 16 (9 / 7) | 43.8% | 0 / 7 (0.0%) | 1 / 7 (14.3%) | 141.9 min median head-committer → verdict (range 44.0–627.8 m) |
| Post-`v11.0.0` (merged ≥ `2026-12-21T16:14:23Z`) | 8 (7 / 1) | 12.5% | 0 / 1 (0.0%) | 0 / 1 (0.0%) | 115.7 min median head-committer → verdict (range 44.0–175.9 m; 6 distinct PRs) |

- **Null/control bound**: head-committer → verdict is an **upper bound** on head-to-reviewer latency (includes CI wait + review turn). Re-derive Window A/B without header skip and re-score against out-of-tree `$HPO_BUS_STATE/dispatched` when the implementation PR opens.
- **Control observation**: CI-red block share moved from `114 / 385` (`29.6%`) in R11 Window A to `0 / 21` post-`2026-12-18`, while `#4803` and `#4797` merged with last-completed `gate` check-run `failure` — confirming CI-source mismatch between GitHub `gate` and out-of-tree/`ciproxy` readiness still drives merge friction.

## 3. Unified Readiness Verdict Contract (schema, `Facts`, precedence, carry)

### 3.1 `head_ready.Answer`, `Facts`, and `--json` schema (revise points 1 & 2)

`head_ready.Answer.answer` stays strictly in `{"ready", "pending", "not-ready"}` (`head_ready.py:30`, `TABLE:49-50`, self-test `:176-179` untouched). `merge_train.py:798,817` keeps `word, rc = ("APPROVAL-OWED", 4) if ans.cause == "approval" else STAGE_WORDS[ans.answer]` (`STAGE_WORDS = {"ready": ("GREEN", 0), "pending": ("WAIT", 3), "not-ready": ("RED", 1)}`; `Stop` → rc `2`). `review_packet.py:232` `STAGE_LINE` keeps matching `ready|pending|not-ready`, and `bus.sh:223` keeps minting on rc `4`.

`merge_train.py classify <sha> --pr <N> --stage <review|verdict|train|merge> [--ciproxy-lane] [--json]` adds `--json` (human line stays unchanged for legacy callers and stubs):

```json
{
  "schema": 1,
  "pr": 4295,
  "asked": "<40-hex>",
  "live": "<40-hex>",
  "stage": "review",
  "word": "GREEN | WAIT | RED | APPROVAL-OWED",
  "answer": "ready | pending | not-ready",
  "cause": "none | moved | conflict | claimnotes-conflict | red-introduced | red-inherited | unread | checks | approval",
  "exit_code": 0,
  "ci_source": "github | ciproxy | both | none",
  "receipt_ref": "refs/heads/probe/ci-4295-<head8> | null",
  "receipt_head": "<40-hex> | null",
  "carried_from": "<40-hex> | null",
  "waits": ["tests / fast (3.14)"],
  "reds": {"<unit>": {"class": "introduced | inherited | unread", "source": "github | ciproxy | both"}},
  "gating_set": "units | ruleset",
  "notes": []
}
```

- **Pure single-gathering `head_ready.Facts`** (`Train.readiness_facts` takes **no `stage`**, preserving `orchestrator_tick.py:1251` memoization across `review` at `:1300` and `merge` at `:762`):
  - Existing fields retained with backward-compatible defaults: `asked`, `live`, `merge_state`, `required_reds` (ruleset-level: `gate` + `SELFTESTS`), `other_reds` (non-required reds, plus `tests / mutation` at `review`/`verdict`), `pending` (ruleset-level pending), `approval`, `named`, `carried`.
  - New fields:
    - `claimnotes_only_dirty: bool = False` — in `Train.readiness_facts`, computed **only** when `row["mergeStateStatus"] == "DIRTY"` by fetching `sha` + `origin/main` (if absent) and calling existing `merge_train.conflicts(self.run, f"origin/{self.base}", sha)` (`:1131`, `text_merge` semantics) plus `git check-attr merge -- <files>` matching `: claimnotes` (`:1743`). `True` iff `conflicts` is non-empty and every path is a `claimnotes` file; `None`/empty/any content file fails closed to `False`.
    - `unit_reds: dict[str, str] | None = None`, `unit_pending: tuple[str, ...] | None = None` — gathered over `judged(gating_names(req))` (`tools/policy/fixtures/required-contexts.json` `gate_required` less `NOT_GATING`) minus `tests / mutation` (held 1/20 healthy controls, `#3869`), with the same `busy` deferral check as `classify_at` (`:2942-2947`). `SELFTESTS` (`intro`) is placed in **both** `required_*` and `unit_*`. When `unit_reds is None` (`unit_pending is None`), `decide` falls back to `required_reds` (`pending`) so legacy `Facts(...)` constructors in `head_ready.py --self-test` stay unchanged.
    - `ciproxy_state: str = "none"` (`"none" | "pass" | "fail" | "invalid" | "non-gate-only"`), `ciproxy_ref`, `ciproxy_head`, `ciproxy_carried_from`, `ciproxy_reds: dict[str, str]`, `ciproxy_lane: bool = False`, `ciproxy_ignored: bool = False`, `red_sources: dict[str, str]`.
  - **`RAISE_GATE` / `approval_owed` rule**: `Train.readiness_facts` evaluates `approval_owed(self, pr, sha, runs, req)` (`:1024-1052`) over **unmodified** `gating_names(req)` (including `RAISE_GATE` and `tests / mutation`) whenever `state == "red"` **or** `RAISE_GATE` is in raw `unit_reds`. If `approval_owed` returns `why`, both `required_reds` and `unit_reds` are cleared and `approval = why` (yielding `APPROVAL-OWED` / rc `4` at all 4 stages). If it returns `None` (e.g., another red or `raise_hold` `Stop`), `RAISE_GATE` remains in `unit_reds` (fail closed).
  - **`Answer.reds`** stays `dict[str, str]` (`name -> class`) for `suffix()` and `ledger.py`; `Answer.reds_detail` (JSON `"reds"`) pairs each class with `source` from `red_sources`.
- **`bus.sh` `review_gate` translation (P836)**: reads JSON; `exit_code == 1` with `cause != "moved"` → rc `5` (`REPAIR-OWED`, non-retriable) naming every unit and source from `reds`; `cause == "moved"` → rc `1` (`REFUSE`).
- **`admit_add` (`merge_train.py:5688`) contract**: calls `self.readiness(h, pr, "train")` (`ciproxy_lane=False`):
  - `not-ready` (`moved`, `conflict`, `red-introduced`, `red-inherited`, `unread`) → **refuse** (`return f"readiness: {ans.cause}: ..."`).
  - `pending` with `cause == "claimnotes-conflict"` → **admit** (eligible for `merge-main` bot / recarry; `merge` refuses until resolved).
  - `pending` with `cause == "checks"` (including `ciproxy`-only `PASS` while GH is `pending`/`absent`) → **admit to spool** (`admit` still waits for GH `green` unless merged via `agy_cloud_admin_merge.py` with `ciproxy_lane=True`).
  - `pending` with `cause == "approval"` → handled by existing `budget-raise` check (`:5736-5738`).
  - `ready` → **admit**.
- **`admit` (`merge_train.py:4890`) contract**: keeps `wait_ci(h, only=head_req)` as the bounded polling loop (aborting immediately on initial verified `ciproxy_state == "fail"` so polls are not burned), then judges via `self.readiness(h, pr, "train", req=head_req)` (`ciproxy_lane=False`); `not-ready` raises `HeadRed` (or `Stop("readiness", ...)` for `moved`/content `conflict`) naming unit + source. `self.ignore` applies only to non-`ciproxy` GH contexts.
- **`agy_cloud_admin_merge.py` contract**: deletes `check_gh_ci_coverage(statusCheckRollup)` (`:139-159`) and removes `statusCheckRollup` from `gh pr view` (`:186`). Calls `merge_train.py classify <head> --repo <repo> --pr <pr> --stage merge --ciproxy-lane --json` via `run_fn` (paginated REST `/check-runs`, `latest_runs` worst-suite rule, `review_carry`, `head_ready.decide`). Refuses before ruleset PUT unless `exit_code == 0` AND `ci_source == "ciproxy"` (if `"both"` or `"github"`, refuses unnecessary ruleset toggle and points to `merge_pr.sh`).

### 3.2 `CI-RECEIPT.md` schema, non-throwing parser, trust boundary & precedence (revise points 4 & 5)

**Extended `CI-RECEIPT.md` headers** (case-insensitive `Key: value` lines; duplicate keys → `invalid`; `agy_cloud_dispatch.py:108` `QUEUE_README` updated in PR 2 to match):
- Required: `PR: #<N>`, `Head: <40-hex>`, `Main: <40-hex>` (merged `origin/main` tip, P844), `Gate-Status: PASS | FAIL`, `Gate-Checks: <comma-separated>` (non-empty).
- Optional: `Selftest-Status: PASS | FAIL | SKIPPED`, `Selftest-Checks: <comma-separated>` (ignored for gate readiness under P810/P848 even when `Selftest-Status: FAIL`), `Mutation-Check: <token>` (e.g. `mutation_table.py --base <sha>`), `Golden-Ref: <40-hex>` (defaults to `Main`), `Failed-Checks: <comma-separated>`.
- Legacy fallback (during transition): if `Gate-Status` and `Selftest-Status` are both absent, map `Status` → `Gate-Status` and `Checks` → `Gate-Checks` — except if every entry in `Checks` is a self-test-only name (`governance / instrument-self-tests` or `selftest`), return `"non-gate-only"`. If `Gate-Status: PASS` and `Status: FAIL` appear together, trust `Gate-Status: PASS` **only** when `Selftest-Status: FAIL`; otherwise fail closed to `"fail"`.

**Pure non-throwing parser in `head_ready.py`**:
`parse_ci_receipt(text, pr, expected_head, *, require_mutation=False, pr_has_claims=False, receipt_main_version=None, live_main_version=None) -> ReceiptResult` (never raises `SystemExit`). `ReceiptResult` carries `state` (`"pass" | "fail" | "invalid" | "non-gate-only"`), `pr`, `head`, `main_sha`, `gate_checks`, `selftest_status`, `mutation_covered`, `golden_ref`, `failed_checks`, `reason`. `agy_cloud_admin_merge.py` wraps `parse_ci_receipt` and exits non-zero on anything other than `"pass"`.
- **P843 (`custom_components/` touched)**: when `require_mutation=True` and `state == "pass"`, require `"tests / mutation"` in `gate_checks` OR `"mutation_table.py --base"` in `Mutation-Check`; else downgrade to `"invalid"` (never downgrades `"fail"`).
- **P844 (`VERSION` / claims)**: when `pr_has_claims=True` and `state == "pass"`, require `receipt_main_version` (`git show <Golden-Ref or Main>:VERSION`) equal to `live_main_version` (`git show origin/main:VERSION`), both readable; else downgrade to `"invalid"` (never downgrades `"fail"`). Also require `Main` to be a valid commit on `origin/main`.

**Trust, provenance & fork-head boundary (`refs/heads/probe/ci-<pr>-<head8>`)**:
1. Commit must be a non-PR-branch commit (e.g. orphan) containing `CI-RECEIPT.md` at root; never read from the PR branch.
2. **Decision 0017 `ours` guard**: refuse any `probe/ci-*` ref when the PR head is not on an origin branch tip of ours (forks cannot supply `ciproxy` receipts).
3. **Signature verification** (mirroring `bus.sh:256` `signed_by_approver`): verify `bus-signature:` over `hpo-bus ciproxy <pr> <tree>` using the owner-designated key (`decision: owner`, §8: approver key `identity-approver.pem`, dedicated `identity-ciproxy.pem`, or API pusher allowlist). Applies symmetrically to **both `PASS` and `FAIL`** (prevents forged `FAIL` DoS and forged `PASS` bypass); while unconfigured or invalid, treat the ref as `"invalid"` with a `notes` warning and fall back to GitHub.
4. **Rollback flag (carry `dr-4`)**: `HPO_IGNORE_CIPROXY=1` skips all `probe/ci-*` reads in `Train.readiness_facts` (`Facts.ciproxy_ignored=True`) while keeping JSON `--stage` reads active.

**Lookup order & tie-breaking** (in `Train.readiness_facts`, skipped if `asked != live` or `HPO_IGNORE_CIPROXY=1`):
1. Check exact `refs/heads/probe/ci-<pr>-<live[:8]>` first. If it exists, evaluate it **alone**: `"pass"`, `"fail"`, `"invalid"`, or `"non-gate-only"`. **Never** fall back from an exact-head `FAIL`, `invalid`, or `non-gate-only` receipt to an older ancestor `PASS`.
2. Only if the exact ref does **not** exist: enumerate `refs/heads/probe/ci-<pr>-([0-9a-f]{8})`, keep verified receipts whose full 40-hex `Head:` (`<anc>`) is an ancestor of `<live>`, order by commit distance `git rev-list --count <anc>..<live>` ascending (tie-break: newest `Main:` committer time, then lexical `<anc>`), and take the first candidate whose carry check passes:
   - Ancestor `PASS` → `review_carry.py <anc> <live> --mode ciproxy --receipt-main <Main>`.
   - Ancestor `FAIL` → `review_carry.py <anc> <live> --mode ciproxy-fail` (**never** carried across any `ci:` bot commit or main merge; prevents deadlocking heads repaired by `closures-autofix`, `claims-autofix`, or `mutation-autofix`). Non-carried ancestor `FAIL` yields `ciproxy_state = "none"` (fresh GH or `ciproxy` run required).

**Complete `head_ready.TABLE` precedence lattice (top-down, all rows)**:

| # | Row condition | `review` | `verdict` | `train` | `merge` | `ciproxy` interaction |
|---|---|---|---|---|---|---|
| 1 | `moved` (`asked != live`) | `not-ready` / `moved` (1) | skip if `carried`, else `not-ready` / `moved` (1) | `not-ready` / `moved` (1) | `not-ready` / `moved` (1) | Never overridden |
| 2 | `conflict` (`DIRTY` and not `claimnotes_only_dirty`) | `not-ready` / `conflict` (1) | `not-ready` / `conflict` (1) | `not-ready` / `conflict` (1) | `not-ready` / `conflict` (1) | Never overridden |
| 3 | `conflict-claimnotes` (`DIRTY` and `claimnotes_only_dirty`) | `pending` / `claimnotes-conflict` (3) | `pending` / `claimnotes-conflict` (3) | `pending` / `claimnotes-conflict` (3) | `not-ready` / `conflict` (1) | Eligible for `merge-main` bot / recarry; never overridden |
| 4 | `introduced` (GH stage-gated red **or** verified `ciproxy_state == "fail"`) | `not-ready` / `red-introduced` (1) | `not-ready` / `red-introduced` (1) | `not-ready` / `red-introduced` (1) | `not-ready` / `red-introduced` (1) | GH red beats `ciproxy PASS`; verified `ciproxy FAIL` vetoes GH `green`/`pending`/`absent` (`#4301` null control). `review`/`verdict` judge `unit_reds`; `train`/`merge` judge `required_reds` |
| 5 | `inherited-named` | `not-ready` / `red-inherited` (1) | `not-ready` / `red-inherited` (1) | `not-ready` / `red-inherited` (1) | `not-ready` / `red-inherited` (1) | Open `decision: owner`; `ciproxy PASS` never overrides |
| 6 | `inherited` | `not-ready` / `red-inherited` (1) | `not-ready` / `red-inherited` (1) | `not-ready` / `red-inherited` (1) | `not-ready` / `red-inherited` (1) | `ciproxy PASS` never overrides |
| 7 | `unread` | `not-ready` / `unread` (1) | `not-ready` / `unread` (1) | `not-ready` / `unread` (1) | `not-ready` / `unread` (1) | `ciproxy PASS` never overrides |
| 8 | `pending` (GH stage-gated pending) | `ciproxy=="pass"` → skip; else `pending` / `checks` (3) | `ready` / `None` (0) | `ciproxy=="pass"` & `ciproxy_lane` → skip; else `pending` / `checks` (3) | `ciproxy=="pass"` & `ciproxy_lane` → skip; else `pending` / `checks` (3) | `invalid`/`non-gate-only`/`none` behave as absent |
| 9 | `approval` (`bool(f.approval)`) | `ready` / `approval` (4) | `ready` / `approval` (4) | `pending` / `approval` (4) | `pending` / `approval` (4) | `ciproxy PASS` never bypasses `0013` approval |
| 10 | *(default fallthrough)* | `ready` / `None` (0) | `ready` / `None` (0) | `ready` / `None` (0) | `ready` / `None` (0) | `ci_source`: `"both"` if GH green & `ciproxy=="pass"`, `"ciproxy"` if GH pending/absent & `ciproxy=="pass"`, `"github"` if GH green only, `"none"` otherwise (reachable at `verdict` only) |

### 3.3 Bot-commit survival, `app_approve.sh` fixes & `review_carry.py --mode` (revise point 6)

Fixes in `tools/pr/app_approve.sh`:
1. `:251` — add `tests/closures_recorded` to `bot_paths` for `"ci: re-record closures"`.
2. `:452-465` — distinguish `tests/mutation_ledger` (strictly **add-only**, excluding only `--diff-filter=A` rows absent at `$v`) from `tests/closures_recorded` (**rewrite-allowed** strictly for `"ci: re-record closures"`, still checked against `$lb:$p` below; bare `ci:` and wrong-author commits stay refused).
3. `:510-527` — expand `.gitattributes` globs (specifically `tests/closures_recorded/**` at `.gitattributes:26`) into concrete file paths across `$t`, `$h`, `$v`, `$mh`, and commits in `$v..$h --not $main` via `git ls-tree -r --name-only <rev> -- <prefix>` filtered by glob, and guard `:512` with explicit existence checks so empty `git rev-parse` strings (`[ "" = "" ] && continue`) can never silently bypass end-state checks (currently lets bare `ci:` rewrite `tests/closures_recorded/*.json` past `:418`, `:425`, `:536`).
4. `:521` — replace `[ "$e" = "$p" ]` with `case "$p" in "$e"|"$e"/*) ;; *) continue ;; esac` so directory entry `tests/closures_recorded` matches concrete paths like `tests/closures_recorded/tests/golden.py.json` (`3d198e8240`).
5. **Trust limit documented (`app_approve.sh:236-238,427`)**: `bot_author` checks `%ae` (author email) only — **not** `%ce` (committer email) or commit signatures, matching `policy_lint.mjs`'s `AUTOFIX_BOT_COMMITS` caveat. Path confinement, add-only `mutation_ledger`, removal-only claim files, and end-state `ledgermerge` checks are the actual security boundary.

**Receipt-carry interface** on `tools/audit/seat/review_carry.py`: add `--mode <verdict|ciproxy|ciproxy-fail>` (default `verdict`, existing callers unchanged) and `--receipt-main <40-hex>`:
- `verdict`: runs `app_approve.sh --carry` only (unchanged).
- `ciproxy`: runs `app_approve.sh --carry` first, then enforces: (i) if any commit in `<anc>..<head> --not <main>` has subject `"ci: re-record closures"`, run `tests/closure.py select --files <three-dot files>` at both `<anc>` and `<head>` and return `FRESH-REVIEW` if `selected(head) - selected(anc)` is non-empty, `MODE: FULL` appears anew, or either read fails (fail closed; matches default `decision: owner` §8 item 2); (ii) if the PR carries claims (`claimed_drift.txt` / `card_claimed_drift.txt` in three-dot diff), compare `git show <receipt_main or anc>:VERSION` against `<head>:VERSION` and return `FRESH-REVIEW` on mismatch or unreadable `VERSION` (P844).
- `ciproxy-fail`: returns `FRESH-REVIEW` if `<anc>..<head> --not <main>` contains any `ci:` bot commit or any main merge; otherwise returns `CARRY` (e.g. `record: the delivery row for #<N>` only).

| Commit in `<anc>..<head> --not origin/main` | Author & path confinement | Review verdict | `ciproxy` `PASS` receipt | `ciproxy` `FAIL` receipt |
|---|---|---|---|---|
| `ci: pin killed mutants` | `github-actions[bot]`, `tests/mutation_budgets.json` + **add-only** `tests/mutation_ledger/` | SURVIVES | SURVIVES | INVALIDATED (no deadlock) |
| `ci: re-record closures` | same bot email, `tests/closures.json` + **rewrite-allowed** `tests/closures_recorded/` (fixes `:251,:452-465,:510-527,:521`) | SURVIVES | SURVIVES iff `selected(head) ⊆ selected(anc)` | INVALIDATED (no deadlock) |
| `ci: drop inherited claims` | same bot email, claim files, **removal-only** | SURVIVES | SURVIVES | INVALIDATED (no deadlock) |
| `claims: drop the claims main already carries after the main merge` | `70032254+tvofi@users.noreply.github.com`, claim files, **removal-only** | SURVIVES | SURVIVES | INVALIDATED (no deadlock) |
| `record: the delivery row for #<N>` | `70032254+tvofi@users.noreply.github.com`, `dev/programme/delivery/<N>.md` | SURVIVES | SURVIVES | SURVIVES |
| `ci: merge main` / clean main merge | 2-parent auto `git merge-tree --write-tree` outside `.gitattributes` drivers; claims pure union or `claimnotes` | SURVIVES | SURVIVES unless `VERSION` moved while PR carries claims (P844) | INVALIDATED (no deadlock) |
| Bare `ci:`, `tests/mutation_ledger/` rewrite, added claim line, wrong `%ae`, hand-resolved conflict, force-push, fork `ours=0` non-merge | fails `app_approve.sh --carry` | INVALIDATES | INVALIDATES | INVALIDATES |

### 3.4 Data flow (after)

```mermaid
sequenceDiagram
    participant Bus as bus.sh (review_gate / dispatch)
    participant Inh as inherited_red.py (GH only)
    participant Pkt as review_packet.py
    participant MT as merge_train.py (readiness_facts)
    participant HR as head_ready.py (decide, parse_ci_receipt)
    participant RC as review_carry.py (--mode)
    participant AM as agy_cloud_admin_merge.py
    Bus->>MT: classify <head> --pr N --stage review --json
    MT->>RC: check probe/ci-N-* (exact first; ciproxy / ciproxy-fail)
    MT->>HR: parse_ci_receipt + decide(Facts, "review")
    HR-->>MT: Answer JSON (answer in ready|pending|not-ready; rc 0|1|2|3|4)
    MT-->>Bus: JSON verdict
    alt rc == 3 (pending) or (rc == 1 and ci_source in github|both)
        Bus->>Inh: GH merged-base inherited check (skipped on ciproxy-only)
    end
    alt rc == 1 (non-moved)
        Bus-->>Bus: REPAIR-OWED rc 5 (unit + source)
    else rc == 0 or 4
        Bus->>Pkt: render --pr N --head <head> (fetch head; carry_audit --extra-ref <head>)
        alt Pkt REFUSE (rc 1)
            Bus-->>Bus: append MINT-REFUSED to $S/mint-events.jsonl (P833)
        else Pkt OK
            Bus-->>Bus: append carry-shadow.jsonl (P837) + mint + MINT-UNFIRED tracking (P847)
        end
    end
    Note over MT,AM: train/admit/admit_add/cloud_relay(--stage train) use ciproxy_lane=False; AM passes --stage merge --ciproxy-lane --json
```

### 3.5 Additional invariants (P833, P835, P837, P838, P847, `inherited_red.py`, `cloud_relay.sh`)

- **P833 / P847**: When `review_packet.py render` exits `1`, `bus.sh dispatch` appends `MINT-REFUSED` to `$S/mint-events.jsonl` and prints a board line. Unconfirmed minted nonces past 5 min emit `MINT-UNFIRED` (owner timer placement: `decision: orchestrator`, §8).
- **`inherited_red.py` placement (revise point 3)**: **stays post-`review_gate` in `bus.sh:219-245`** (not in `readiness_facts`: it runs `git log -n 400`, downloads Actions job logs, and runs `tests/closure.py select`, too heavy for every tick pass). When `exit_code == 1` and `ci_source == "ciproxy"`, `bus.sh` **skips** `inherited_red.py` (it only queries GitHub `ci.yml` runs at `inherited_red.py:182-183` and would emit false `CLEAR`/`UNREAD`). When `ci_source` is `"github"` or `"both"`, run `inherited_red.py` for GH-sourced reds only.
- **`cloud_relay.sh:288` (revise point 3)**: moved into **PR 2** (reconciling §5 and §7). Changes `classify "$cl" --repo ... --pr "$pr"` to `classify "$cl" --repo ... --pr "$pr" --stage train --json` — **not** `--stage verdict`, because `verdict` returns `ready` (rc `0`) on `pending` checks (`head_ready.py:47`), which would post `pending-ci` drafts prematurely! `--stage train` preserves rc `0|4` relay, `3` hold pending, `1` hold red / timeout, `2` hold unread.
- **P835 (early return shadow)**: `cloud_dispatch.py:325` is reviewer **prompt text** pinned verbatim by `cloud_dispatch.py:2292-2316`, **not** a polling hook (carry `dr-6`). The P835 shadow poll executes in the out-of-tree reviewer launcher / beat poll (or `orchestrator_tick.py` periodic pass over active dispatched heads), calling `merge_train.py classify <head> --pr <N> --stage review --json` and appending would-fire rows to `$S/early-return-shadow.jsonl` without posting (20 dispatches; must fire on an in-flight red from `red-timing.txt`, silent on green). `cloud_dispatch.py:325` stays untouched until post-shadow graduation (`decision: owner`).
- **P837 (carry shadow)**: At `bus.sh dispatch` where `last_merge_verdict` returns `rh != h`, append `{ts, pr, reviewed_head, head, answer, reason}` to `$S/carry-shadow.jsonl` (leaving `$S/dispatched`'s 6-field readers untouched). No routing change; file-disjointness carry stays **refused** (passes 6 blocked heads).
- **P838 (single verdict vocabulary, revise points 7 & 8)**:
  - `.claude/workflows/web-fix-wave.js`: add `'introduced-red'` to `VERDICT_CLASSES` and `VERDICT_CLAUSES` (`'fix-review.md step 11'`), add flat single-quote `const VERDICT_ALIASES = { ... }` (10 red spellings → `'ci-red'`, 3 conflict spellings → `'conflict'`; self-test pins values ∈ `VERDICT_CLASSES`, keys ∩ `VERDICT_CLASSES` = ∅), and fold in `parseVerdict` (`:334-340`, preserving raw spelling in `why`).
  - `dev/governance/roles/fixer.md:307-310` AND `tools/audit/seat/bus.sh:723` (`MECHANICAL_CLASSES`) **both** add `introduced-red` in **PR 1**, keeping `bus.sh:2432-2440` green on both PR 1 and PR 2.
  - **Single extractor / `agreement.mjs` contract**: `VERDICT_CLASSES` regex (`agreement.mjs:576-578`) stays untouched. `tools/policy/policy_lint.mjs` exports `blockClassAliases()` (using `const VERDICT_ALIASES = \{([^}]*)\}`) plus `--verdict-aliases` CLI JSON output and folds in `statsHistogram` (`:3045`). `tools/policy/check-wave-script.mjs` imports `blockClassAliases` from `policy_lint.mjs` (same pattern as `:717`). `bus.sh:724` `mechanical_block` reads aliases via `node "$ROOT/tools/policy/policy_lint.mjs" --verdict-aliases` (same `node` dependency as `bus.sh:475`, failing closed to rc `1` on error). PR 1 registers `const VERDICT_ALIASES = \{([^}]*)\}` in `agreement.mjs` `SHARED_GRAMMARS` ending `(awaits tools/audit/seat/review_strength.py)` so neither PR 1 nor PR 2 trips the base-restored `agreement.mjs` grader (`governance.yml:1920`). PR 2 adds `ALIASES_RE` in `review_strength.py` reusing `PAIR_RE` (`:148`).
  - **`REAL_EXTRA` frozen (`review_strength.py:126-128,1287-1288`)**: keep `REAL_EXTRA` unchanged (`len == 9`, including `'tests-red'`, matching `dev/audit/rounds/round10/D13/yield-probe.md`). Fold aliases on read in `review_strength.load` (`:166`), storing both `raw_cls` and canonical `cls` and computing `real = (raw_cls in real_set) or (cls in real_set)` so `_self_test_guardrail:1293-1296` stays green.
  - **`N-vocabulary-drift` scope**: `introduced-red` is already in `review_packet.py:151` `SIGNALS`. Scope the scan to `VERDICT_SIGNALS = ("red-unanswered", "required-red", "introduced-red")` (`:150-151,802-818`), asserting each is in `VERDICT_CLASSES ∪ keys(VERDICT_ALIASES)`; document the remaining 9 entries (`carry-audit`, `figure-lint`, `moved-head`, `head-note`, `structure`, `host-path`, `hot-file`, `handoff-not-applied`, `carry-landed`) as packet-only non-verdict signals.
  - **Group 14 & fixtures**: `check-wave-script.mjs` group 14 (`:706-745`) stays green for `1418`, `1429`, and `not-a-real-class`, and gains two parity rows (`tests-red` → `ci-red`, `merge-conflict` → `conflict`). `tools/policy/fixtures/policy-loop/friction-keys.json` (`policy_lint.mjs:3881-3883`) and `friction-families.json` contain zero alias keys and remain unchanged.
- **P847 (`carry_audit.py` & `review_packet.py`, carry `dr-2`)**: add `--extra-ref` to `tools/audit/carry_audit.py` `check` (`:1003`) and pass `extra_ref=a.extra_ref` at **both** `load_dests(...)` call sites (`:1039` and `:1043`). In `tools/audit/seat/review_packet.py:886`, ensure `<head>` is fetched locally (`git cat-file -e <head>^{commit}` else `git fetch --no-tags origin <head>` / `refs/pull/<pr>/head`) before passing `--extra-ref <head>`, so `carry_issues(repo, extra_ref)` (`:575`) never silently returns empty. Paginate `review_packet.py:315` (`check-runs`).

## 4. Alternatives considered and rejected

1. **Patch `bus.sh` and `merge_train.py` directly without extending `head_ready.py`**: duplicates precedence rules across `review_gate`, `post_verdict`, `admit_add`, `cloud_relay.sh`, and `agy_cloud_admin_merge.py` — recreating P834/`#3379` drift.
2. **Pass `--stage verdict` at `cloud_relay.sh:288`**: `head_ready.py:47` returns `ready` on `pending` at `verdict`, which would post `pending-ci` drafts before CI finishes. Rejected in favor of `--stage train`.
3. **Move `inherited_red.py` into `Train.readiness_facts`**: runs Actions log downloads and `tests/closure.py select` inside the per-tick gathering loop. Rejected; stays post-`review_gate` in `bus.sh:219-245`.
4. **Drop `'tests-red'` from `REAL_EXTRA`**: breaks `review_strength.py:1287-1288` against frozen round-10 `yield-probe.md`. Rejected; keep `REAL_EXTRA` frozen and check `raw_cls`.
5. **File-disjointness carry / hold all dispatches until CI concludes / gate `tests / mutation` at `review`**: unchanged rejections from Round 1 (6 blocked heads passed; +654 min/cycle latency; `#3869` 1/20 healthy held).

## 5. Sibling sites (enumerated by command at `31b63d0796`)

`git grep -n -E 'head_ready|merge_train\.py["\x27, ]+classify|review_carry\.py|bot_paths|bot_author|MECHANICAL_CLASSES|VERDICT_CLASSES|VERDICT_CLAUSES|CI-RECEIPT\.md|probe/ci-' -- tools/ .claude/workflows/ dev/governance/ | grep -v 'self-test\|selftest\|_test'` (203 hits).

- **PR 1 (policy / CODEOWNERS + 1-line `bus.sh` sync)**: `.claude/workflows/web-fix-wave.js:215-340`, `dev/governance/roles/fixer.md:307-310`, `tools/audit/seat/bus.sh:723` (`MECHANICAL_CLASSES` only), `tools/policy/policy_lint.mjs:2608-2660,3045`, `tools/policy/check-wave-script.mjs:706-745`, `tools/policy/agreement.mjs:570-580`, `tools/audit/carry_audit.py:1003,1039,1043`.
- **PR 2 (unowned readiness engine & callers, `after=[PR 1]`)**: `tools/audit/seat/head_ready.py`, `tools/pr/app_approve.sh:236-251,452-465,510-527`, `tools/audit/seat/review_carry.py`, `tools/audit/seat/merge_train.py:443,798-820,1024-1052,2935-3016,4860-4912,5688-5748,13770-13780`, `tools/audit/seat/bus.sh:210-250,601-659,671-684,724-730,840-922`, `tools/audit/seat/cloud_relay.sh:288` (now in scope, `--stage train --json`), `tools/audit/seat/review_packet.py:150-151,205-255,305-321,802-818,886`, `tools/audit/seat/agy_cloud_admin_merge.py:70-202`, `tools/audit/seat/agy_cloud_dispatch.py:108` (`QUEUE_README`), `tools/audit/seat/review_strength.py:132,144-166,1287-1296`, `tools/audit/seat/ledger.py:811-830` (carry `dr-3`: surface `ci_source`/`ciproxy` reds without masking GH `gate race` notes).
- **Verified unchanged / out of scope**: `tools/audit/seat/merge_pr.sh:547` (already calls `--stage merge`, `ciproxy_lane=False`), `tools/audit/seat/orchestrator_tick.py:762,1251,1300` (single-gathering preserved; optional host for P835 shadow poll), `tools/audit/seat/cloud_dispatch.py:325` (prompt text pinned at `:2292-2316`; carry `dr-6`), `tools/audit/seat/postmerge.py:46` (`--main`), `tools/audit/seat/proof_watch.py:229,247`, `tools/audit/seat/ci-watch.sh:34`, `tools/audit/seat/pulse.py:119` (reads verdict word only, not block class; carry `dr-3`), `tools/audit/merge_throughput.py:1095` (uses `rs.VERDICT_RE`; optional alias-folding follow-up; carry `dr-3`), `dev/governance/rules/ci-autofix.md:79` (carry `dr-5`).
- **Null control (no D12 product setups)**: instrument-only; zero `probe/ci-*` refs (or `HPO_IGNORE_CIPROXY=1`) behaves identically to GitHub-only `head_ready.py` today.

## 6. Evidence & test plan (by file)

1. **`tools/audit/seat/head_ready.py --self-test`** (+ `tests/entities.py`): matrix over `(gh × ciproxy × stage × claimnotes_only_dirty × ciproxy_lane × HPO_IGNORE_CIPROXY)`, verifying all 10 `TABLE` rows, `answer ∈ {ready, pending, not-ready}`, `APPROVAL-OWED` rc `4` over full `gating_names(req)`, `#4301` null control (GH `green` + signed `ciproxy FAIL` → `not-ready`), `#4295/#4298/#4308/#4314` (GH `pending` + signed `ciproxy PASS` → `ready` at `review`/`verdict`, `pending` at `train`/`merge` unless `ciproxy_lane=True`), exact-`FAIL`/invalid never falling back to ancestor `PASS`, unsigned `probe/ci-*` rejected as `invalid`, `Selftest-Status: FAIL` ignored when `Gate-Status: PASS`, P843/P844 downgrades, `claimnotes`-only `DIRTY` → `pending` (`review`/`verdict`/`train`) vs `not-ready` (`merge`), and `HPO_IGNORE_CIPROXY=1` ignoring both `PASS` and `FAIL` (carry `dr-4`).
2. **`tools/audit/seat/merge_train.py --self-test`**: single-gathering `readiness_facts` (no `stage` arg) preserves `orchestrator_tick.py:1251`; `approval_owed` fires when `RAISE_GATE` fails alone; `tests / mutation` held at `train`/`merge` but not `review`/`verdict` (`#3869`); `admit_add` refuses `not-ready` and admits `ciproxy`-only `PASS` (`pending`/`checks`) and `claimnotes`-only `DIRTY`; `admit` aborts early on `ciproxy FAIL`.
3. **`tools/audit/seat/bus.sh --self-test`** (+ **`cloud_relay.sh --self-test`**): PR 1 confirms `fixer.md` == `MECHANICAL_CLASSES` (`introduced-red`) and `⊆ VERDICT_CLASSES` (`:2432-2440`). PR 2 verifies `review_gate` JSON parsing (`not-ready` → rc `5`, `moved` → rc `1`), `inherited_red.py` skipped when `ci_source == "ciproxy"`, `mechanical_block` folding `tests-red` → `ci-red` via `policy_lint.mjs --verdict-aliases`, `MINT-REFUSED` (P833), `carry-shadow.jsonl` (P837), `MINT-UNFIRED` (P847), and `cloud_relay.sh:288` holding `pending-ci` drafts under `--stage train --json` when checks are `pending`.
4. **`tools/audit/seat/agy_cloud_admin_merge.py --self-test`**: routes through `merge_train.py classify --stage merge --ciproxy-lane --json`; accepts verified carried ancestor `PASS`, refuses `FRESH-REVIEW`, `ci_source == "github"`, unsigned receipts, `invalid`/P843/P844 failures, and `DIRTY` before any ruleset PUT.
5. **`tools/audit/seat/review_carry.py --self-test`** (+ `app_approve.sh` checks): genuine `ci: re-record closures` rewriting `tests/closures_recorded/tests/golden.py.json` → `CARRY`; bare `ci:` commit rewriting `tests/closures_recorded/tests/golden.py.json` → **refused** (proves `:510-527` glob bypass closed!); wrong `%ae` → **refused**; `mutation_ledger` rewrite → **refused**; `--mode ciproxy` rejects scope expansion and P844 `VERSION` change with claims; `--mode ciproxy-fail` returns `FRESH-REVIEW` after any `ci:` bot commit or main merge (no deadlock) and `CARRY` after `record: the delivery row for #<N>`.
6. **`tools/audit/carry_audit.py --self-test` + `review_packet.py --self-test` + `review_strength.py --self-test` + `check-wave-script.mjs` + `policy_lint.mjs`**: `--extra-ref` exercised on both `:1039` and `:1043` with fetched `<head>`; >100 check-runs pagination; `N-vocabulary-drift` over `VERDICT_SIGNALS`; `REAL_EXTRA` `len == 9` + `tests-red` raw check; group 14 parity rows (`tests-red` → `ci-red`, `merge-conflict` → `conflict`).
7. **Mutation targets**: flip P834 precedence, fall back past exact-head `invalid`, restore `[ "" = "" ]` glob skip in `app_approve.sh:512`, drop `extra_ref` at `:1039` or `:1043`, switch `cloud_relay.sh:288` to `--stage verdict`, suppress `RAISE_GATE` before `approval_owed`, drop `introduced-red` from `MECHANICAL_CLASSES`, drop signature check on `probe/ci-*`, ignore `HPO_IGNORE_CIPROXY=1` — each must fail its targeted test. No golden fixtures move.

## 7. Implementation split, hot files, risk & rollback (revise point 8)

- **PR 1 (policy / `CODEOWNERS`-gated + 1-line `bus.sh` sync, `after=[]`)**: `.claude/workflows/web-fix-wave.js`, `dev/governance/roles/fixer.md:307-310`, `tools/audit/seat/bus.sh:723` (`MECHANICAL_CLASSES` one-line edit so `bus.sh:2432-2440` stays green on both PRs), `tools/policy/policy_lint.mjs`, `tools/policy/check-wave-script.mjs`, `tools/policy/agreement.mjs` (`SHARED_GRAMMARS` awaits `review_strength.py`), `tools/audit/carry_audit.py`.
- **PR 2 (unowned readiness engine & callers, `after=[PR 1]`)**: `tools/audit/seat/head_ready.py`, `tools/pr/app_approve.sh`, `tools/audit/seat/review_carry.py`, `tools/audit/seat/merge_train.py`, `tools/audit/seat/bus.sh` (JSON callers, `inherited_red.py` skip, `mechanical_block` alias reader, P833/P837/P847), `tools/audit/seat/cloud_relay.sh:288`, `tools/audit/seat/review_packet.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/agy_cloud_dispatch.py:108`, `tools/audit/seat/review_strength.py`, `tools/audit/seat/ledger.py:812`.
- **Hot files**: `tools/audit/seat/bus.sh`, `tools/audit/seat/merge_train.py`, `tools/audit/seat/cloud_relay.sh` (coordinate with `R12-INSTR-PREPR-SIMPLIFY`, `R12-INSTR-OWED-LINES`; no `*_budgets.json` names any primary file).
- **Risk & rollback**: primary risks are false `PASS` from stale/forged `ciproxy` receipts and `%ae`-only author-metadata spoofing in `app_approve.sh:236-238` (mitigated by path confinement, add-only `mutation_ledger`, removal-only claims, end-state `ledgermerge`, `ours` guard, symmetric `bus-signature` requirement, P843/P844 preconditions, P834 fail-veto). Immediate rollback: set `HPO_IGNORE_CIPROXY=1` (carry `dr-4`) or revert PR 2; both new ledgers (`mint-events.jsonl`, `carry-shadow.jsonl`) are append-only with no state migration.

## 8. Owner decisions & `CODEOWNERS` paths

- **Code-owned paths requiring `@tvofi` approving review (`.github/CODEOWNERS`, all isolated to PR 1)**:
  - `.github/CODEOWNERS:58` — `dev/governance/roles/fixer.md`
  - `.github/CODEOWNERS:114` — `tools/audit/carry_audit.py`
  - `.github/CODEOWNERS:159` — `.claude/workflows/web-fix-wave.js`
- **Open decisions routed (not settled by this design)**:
  1. `decision: owner` — `head_ready.py` row `inherited-named` remains refusing at all stages until ruled in `dev/programme/RULINGS.md`.
  2. `decision: owner` — `ciproxy` receipt survival across `ci: re-record closures` (unconditional vs diff-scope-unchanged; design defaults fail-closed to unchanged).
  3. `decision: owner` — graduating P835 (early `ci-red` return) after 20-dispatch shadow and P837 (carry routing) after 1-week shadow.
  4. `decision: owner` — trust/signing identity required on `refs/heads/probe/ci-<pr>-<head8>` (reusing `identity-approver.pem`, dedicated `identity-ciproxy.pem`, or API pusher allowlist; design fails closed while unconfigured).
  5. `decision: orchestrator` — whether the out-of-tree mint loop or `cloud_dispatch.py` host owns the 5-min `MINT-UNFIRED` alarm timer.
- **Carries**: `Carry: R12-DESIGN-REVIEW-READINESS (P835 shadow 20-dispatch verification)`; `Carry: R12-DESIGN-REVIEW-READINESS (P837 1-week carry-shadow review)`; `Carry: dismissed: interim rule keeps ciproxy self-test leg excluded (P810, P848)`.
- **Handoff**: seat token count not reported by harness.
