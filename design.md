# Design: `R12-DESIGN-REVIEW-READINESS` (P810, P833–P838, P847)

- **Base SHA (`origin/main`)**: `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (no predecessor handoff; `after=[]`, `size=L`, `gates_finders=false`, `source=proposal-triage`).
- **Scope**: design only; no production, `VERSION`, manifest, or `RELEASE_NOTES.md` edits.
- **Inputs read**: `dev/programme/triage/r11-roundend.md` (P810, P833–P838, P847), `dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md`, `dev/audit/rca/r11-tests-red-at-review.md`, `dev/audit/rca/R11-FRICTION-HEAD-MOVED.md`, `dev/audit/rca/R11-FRICTION-UNTAUGHT.md`, `dev/governance/roles/designer.md`, `dev/governance/dimensions/D7.md`, `tests/seam_map.json`.
- **Card L5 counts** (`git log --first-parent --since=2026-11-15 origin/main -- <file> | wc -l`): `merge_train.py` 17, `bus.sh` 10, `cloud_relay.sh` 8, `review_packet.py` 5, `.claude/workflows/web-fix-wave.js` 4 (all ≥4: simplify/redirect to pure owners, no patches); `review_strength.py` 3, `head_ready.py` 2, `review_carry.py` 1, `agy_cloud_admin_merge.py` 1, `tools/pr/app_approve.sh` 0.
- **Sibling designs**: `design/r12-seam-test-gates` (`design.md`, covers `#4555`/`#4574`/`#4591`-`#4594` test gates) and `design/r12-eval-regret-installs` (`design.md`) have zero overlap with the files here. `tests/seam_map.json` covers `custom_components/` `coordinator.py` methods only (none touched here).

## 1. Owning seams (one owner per concern)

| Concern | Single owner | Callers (no duplicated logic) |
|---|---|---|
| Readiness decision, source precedence, verdict JSON schema | `tools/audit/seat/head_ready.py` (pure, zero I/O) | `merge_train.py` (`Train.readiness_facts` gathers facts once), `bus.sh`, `merge_pr.sh`, `cloud_relay.sh`, `review_packet.py`, `proof_watch.py`, `orchestrator_tick.py`, `agy_cloud_admin_merge.py`, `ledger.py` |
| Bot-commit & ancestor carry predicate | `tools/pr/app_approve.sh` (`bot_author`, `bot_paths`, `--carry`) | `tools/audit/seat/review_carry.py`, `merge_train.py` (`admit_add`/`admit`), `agy_cloud_admin_merge.py` |
| Verdict block-class vocabulary & aliases | `.claude/workflows/web-fix-wave.js` (`VERDICT_CLASSES`, `VERDICT_CLAUSES`, new alias map) | `tools/audit/seat/bus.sh` (`mechanical_block`), `tools/policy/policy_lint.mjs`, `tools/audit/seat/review_strength.py`, `tools/policy/check-wave-script.mjs` |
| Carry-file destination lookup | `tools/audit/carry_audit.py` (`load_dests`, `extra_ref`) | `tools/audit/seat/review_packet.py` |

No two modules decide readiness or bot survival independently. `tools/audit/seat/head_ready.py` already exists on `origin/main` (`fa3ac7e09b`, `fcae99ce15`) and owns `STAGES`, `TABLE`, `class_red`, `decide`; it is extended, not replaced.

## 2. Re-measured Round 12 baseline (and null/control bounds)

Committed Round 11 evidence (`dev/audit/rca/r11-friction-families/`) vs live read-only GitHub API enumeration over merged PRs with `merged_at >= 2026-12-18T00:00:00Z` (latest 100 closed PRs sorted by `updated`; `hpo-approver[bot]` comments matching `^Fix review: (merge|blocked) <40-hex>`):

| Window | Verdicts (merge / blocked) | Block share | CI-red share of blocks | Conflict share of blocks | Latency measure |
|---|---:|---:|---:|---:|---|
| R11 Window A (`perpr-A.tsv`, `v10.0.0..3a8d14d2e8`) | 1019 (636 / 383) | 37.6% | 112 / 383 (29.2%) | 21 / 383 (5.5%) | 51.0 min median reviewer turn (`red-timing.txt`, n=114; in-flight conclusion after dispatch median 22.8 min, n=65; known-red 35: `tests / mutation` 17, other units 18; no-failed 14) |
| R11 Window B (`perpr-B.tsv`, `v10.4.10..82fd691f54`) | 38 (17 / 21) | 55.3% | 0 / 21 (0.0%) | 0 / 21 (0.0%) | not re-timed in `red-timing.txt` |
| Merged ≥ `2026-12-18T00:00Z`, verdict < `2026-12-19T15:00Z` | 21 (7 / 14) | 66.7% | 0 / 14 (0.0%) | 1 / 14 (7.1%) | 198.2 min median head-committer → verdict (range 51.5–1228.5 m) |
| Verdict ≥ `2026-12-19T15:00Z` (post-triage) | 26 (19 / 7) | 26.9% | 0 / 7 (0.0%) | 0 / 7 (0.0%) | 144.7 min median head-committer → verdict (range 44.0–627.8 m) |
| Merged ≥ `2026-12-21T00:00Z` (closeout + R12 start) | 16 (9 / 7) | 43.8% | 0 / 7 (0.0%) | 1 / 7 (14.3%) | 141.9 min median head-committer → verdict (range 44.0–627.8 m) |
| Post-`v11.0.0` (merged ≥ `2026-12-21T16:14:23Z`) | 8 (7 / 1) | 12.5% | 0 / 1 (0.0%) | 0 / 1 (0.0%) | 115.7 min median head-committer → verdict (range 44.0–175.9 m; 6 distinct PRs, `#4797` and `#4804` carry two comments each) |

- **Null/control bound**: head-committer → verdict is an **upper bound** on head-to-reviewer latency because it includes CI wait and the review turn; exact dispatch timestamps live only in out-of-tree `$HPO_BUS_STATE/dispatched`. Re-score against `$HPO_BUS_STATE/dispatched` once the implementation PR opens.
- **Control observation**: CI-red block share dropped from 29.2% in R11 Window A to 0/21 in PRs merged since `2026-12-18` (cloud CI / starvation shifted blocks to `class-open` 10/21 and `mutation-vacuous` 2/21), while `#4803` and `#4797` merged with last-completed `gate` check-run `failure` (80 and 66 check-runs respectively) — confirming CI-source mismatch between GitHub `gate` and out-of-tree/ciproxy readiness still governs merge latency.

## 3. Unified Readiness Verdict Contract (schema & precedence)

### 3.1 Single-source verdict JSON (`merge_train.py classify <sha> --pr <N> --stage <review|verdict|train|merge> --json`)

`head_ready.Answer` gains structured fields serialized as one JSON object (human line output stays unchanged for existing callers, with `--json` added so `bus.sh` stops scraping stdout with `sed`):

```json
{
  "schema": 1,
  "pr": 4295,
  "asked": "<40-hex>",
  "live": "<40-hex>",
  "stage": "review",
  "answer": "ready | pending | not-ready | approval-owed",
  "cause": "none | moved | conflict | red-introduced | red-inherited | unread | checks | approval",
  "exit_code": 0,
  "ci_source": "github | ciproxy | both | none",
  "receipt_ref": "refs/heads/probe/ci-4295-<head8> | null",
  "receipt_head": "<40-hex> | null",
  "carried_from": "<40-hex> | null",
  "waits": ["tests / fast (3.14)"],
  "reds": {"<unit>": {"class": "introduced | inherited | unread", "source": "github | ciproxy"}},
  "gating_set": "units | ruleset",
  "notes": []
}
```

- **Exit codes** (contract preserved across `merge_train.py`, `bus.sh`, `merge_pr.sh`, `review_packet.py`): `0` = `ready` (`GREEN`), `1` = `not-ready` (`RED`), `2` = unreadable (`REFUSE`), `3` = `pending` (`WAIT`), `4` = `approval-owed` (`APPROVAL-OWED`).
- **`bus.sh` `review_gate` translation** (P836): `merge_train.py classify --stage review` returns `1` (`not-ready`); `review_gate` translates non-`moved` `1` to `5` (`REPAIR-OWED`, non-retriable) naming every unit and source from the JSON `reds` map, and `moved` to `1` (`REFUSE`).
- **Gating set by stage** (P836): `review` and `verdict` judge `gating_names(required)` (from `tools/policy/fixtures/required-contexts.json` `gate_required`) minus `budget-raise-gate / budget-raise-gate` (handled by `approval_owed`) and minus `tests / mutation` (pinned by `mutation-autofix`; holding on it hit 1/20 healthy controls, `#3869`). `train` and `merge` judge `required` (`gate` for ruleset, plus `introduced` self-test steps). Non-required units (e.g., `tests / replay`, `tests / nightly-ha`) stay in `other_reds` and never hold dispatch (P836 control).

### 3.2 Accepted CI sources & disagreement precedence (P810, P834)

1. **GitHub Actions check runs** (`repos/<repo>/commits/<sha>/check-runs?per_page=100`, paginated, `latest_runs` worst-suite rule for `gate`).
2. **Cloud CI receipt (`ciproxy`)**: `refs/heads/probe/ci-<pr>-<head8>` (or carried ancestor `probe/ci-<pr>-<anc8>`, §3.3) holding `CI-RECEIPT.md` parsed with the strict key checks from `agy_cloud_admin_merge.py` `parse_ci_receipt` (`PR`, exact 40-hex `Head`, `Status: PASS|FAIL`, non-empty `Checks`).
   - **Interim scope rule (P810, P848)**: read **only the gate leg** from `CI-RECEIPT.md`; ignore self-test leg reds (57/83 environment reds and `#4333` load flake).
   - **Precondition (P843, P844)**: on diffs under `custom_components/`, a `PASS` receipt must cover `tests / mutation` (or `mutation_table.py --base origin/main`) and have graded against the merged `main` tip (not a stale merge base when a stamp moved `VERSION`/`claims-for`).
   - **Malformed/missing receipt**: treated as absent (`unread` if GitHub is also absent), never `PASS`.

Precedence lattice (evaluated top-down, fail-closed; fixes P834):

| GitHub reading | `ciproxy` receipt (gate leg) | Combined result |
|---|---|---|
| any concluded `red-introduced` (in stage gating set) | any | `not-ready` (`red-introduced`, names source) |
| `green` or `pending` or `absent` | valid `Status: FAIL` (exact head or carried ancestor) | `not-ready` (`red-introduced`, `ci_source=ciproxy`; **vetoes GitHub green**, `#4301` null control) |
| `pending` or `absent` (no non-aggregate GH check red) | valid `Status: PASS` | `ready` at `review` & `verdict` (`ci_source=ciproxy`); at `train` & `merge`: `ready` only via `agy_cloud_admin_merge.py` lane, else `pending` (`checks`) |
| `green` | valid `Status: PASS` | `ready` (`ci_source=both`) |
| `green` | absent / invalid | `ready` (`ci_source=github`) |
| `pending` or `absent` | absent / invalid | `pending` (`checks`, or `not-ready`/`unread` if API unreadable) |
| any | non-gate leg only | ignored for gate readiness (interim rule) |

### 3.3 Bot-commit and ancestor survival rules (P810, P847)

Single predicate: `tools/pr/app_approve.sh --carry <anc> <head>` via `tools/audit/seat/review_carry.py`. Exact survival matrix (differs between a **review verdict** and a **`ciproxy` receipt** only where a bot commit can alter test selection or golden base):

| Commit in `<anc>..<head> --not origin/main` | Author & path confinement | Review verdict | `ciproxy` gate receipt |
|---|---|---|---|
| `ci: pin killed mutants` (`mutation-autofix`, `.github/workflows/tests.yml:3219`) | `github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>`, `tests/mutation_budgets.json` + **add-only** new files under `tests/mutation_ledger/` | SURVIVES | SURVIVES (production code untouched; existing ledger rows untouched) |
| `ci: re-record closures` (`closures-autofix`, `.github/workflows/tests.yml:2663`) | same bot email, `tests/closures.json` + `tests/closures_recorded/` (**gap**: `app_approve.sh:251` omits `tests/closures_recorded/` and lines `526-527` do not expand `tests/closures_recorded/**` from `.gitattributes`) | SURVIVES (after fixing `app_approve.sh:251,526-527`) | SURVIVES only if no script newly enters the PR's diff scope; else INVALIDATED (re-run gate leg) |
| `ci: drop inherited claims` (`claims-autofix`, `.github/workflows/tests.yml:2931`) | same bot email, `tests/golden/claimed_drift.txt` or `tests/golden/card_claimed_drift.txt`, **removal-only** (0 added lines) | SURVIVES | SURVIVES |
| `claims: drop the claims main already carries after the main merge` | `70032254+tvofi@users.noreply.github.com`, claim files only, removal-only | SURVIVES | SURVIVES |
| `record: the delivery row for #<N>` | `70032254+tvofi@users.noreply.github.com`, `dev/programme/delivery/<N>.md` only | SURVIVES | SURVIVES |
| `ci: merge main` (`.github/workflows/merge-main.yml:4`) or clean main merge | 2-parent automatic `git merge-tree --write-tree` outside `.gitattributes` `merge=` files; claim files = pure union or main's `claimnotes` output | SURVIVES | SURVIVES unless `VERSION` changed on main while PR carries claims (`claims-for` mismatch, P844) |
| `ci: record nightly kills` / `ci: record delivery rows` (on a PR branch) | not allowlisted in `bot_paths` | INVALIDATES | INVALIDATES |
| Any rewrite/delete of existing `tests/mutation_ledger/` row, added claim line, wrong author, non-merge commit outside driver paths, hand-resolved conflict, force-push, or fork head (`ours=0`, decision 0017) with non-merge commit | fails `app_approve.sh --carry` | INVALIDATES | INVALIDATES |

### 3.4 Data flow (after)

```mermaid
sequenceDiagram
    participant Bus as bus.sh / dispatch
    participant Pkt as review_packet.py
    participant MT as merge_train.py (readiness_facts)
    participant HR as head_ready.py (decide)
    participant RC as review_carry.py / app_approve.sh
    participant AM as agy_cloud_admin_merge.py
    Bus->>MT: classify <head> --pr N --stage review --json
    MT->>RC: check probe/ci-N-<anc8> carry + bot rules
    MT->>HR: decide(Facts with GH + ciproxy + gating_names, "review")
    HR-->>MT: ReadinessVerdict JSON (rc 0|1|2|3|4)
    MT-->>Bus: JSON verdict
    alt rc == 1 (red-introduced, non-moved)
        Bus-->>Bus: REPAIR-OWED rc 5 (names unit + source)
    else rc == 0 or 4
        Bus->>Pkt: render --pr N --head <head> (carry_audit --extra-ref <head>)
        alt Pkt REFUSE (rc 1)
            Bus-->>Bus: emit MINT-REFUSED board line (P833)
        else Pkt OK
            Bus-->>Bus: append shadow carry row (P837) + mint nonce + confirm fired (P847)
        end
    end
    Note over MT,AM: train/merge stages call the same head_ready contract (FG-5: admit_add calls stage=train; AM accepts carried ciproxy PASS)
```

### 3.5 Additional design invariants (P833, P835, P837, P838, P847, FG-5)

- **P833 / P847 (mint visibility)**: When `review_packet.py render` exits `1` (`REFUSE`), `bus.sh dispatch` appends a `MINT-REFUSED` record to `$S/mint-events.jsonl` and prints a `MINT-REFUSED #<pr> <head8> <signal>` line for the board (never silent exit). When `dispatch` mints a nonce, it stays pending-fire until the launcher confirms start; an unconfirmed row past 5 min surfaces as a `MINT-UNFIRED` board line (prevents `#4348` 80 min, `#4332` >3 h).
- **P835 (early return on in-flight red)**: During an active review, poll `merge_train.py classify <head> --pr <N> --stage review --json` (same gating set as P836). On `not-ready` with `red-introduced`, post `Fix review: blocked <head40> ci-red: <unit> (<source>)` and stop. **Shadow-only rollout first**: 20 dispatches logging would-fire without posting; must fire on an in-flight red from `dev/audit/rca/r11-friction-families/red-timing.txt` and stay silent on green heads. Never changes the merge decision.
- **P837 (carry shadow ledger)**: At every `bus.sh dispatch` where `last_merge_verdict` returns `rh != h`, append `{ts, pr, reviewed_head, head, answer, reason}` to `$S/carry-shadow.jsonl` (separate file so `$S/dispatched`'s 6-field readers stay untouched). No routing change. File-disjointness carry stays **refused** (would pass 6 blocked heads: 4 red, 2 `introduced-red`).
- **P838 (single verdict vocabulary)**: Add `introduced-red` to `VERDICT_CLASSES`, `VERDICT_CLAUSES` (`'fix-review.md step 11'`), `MECHANICAL_CLASSES`, and `dev/governance/roles/fixer.md`'s mechanical-only paragraph. Add one alias literal beside `VERDICT_CLASSES` in `.claude/workflows/web-fix-wave.js`: red spellings (`tests-red`, `test-red`, `red-check`, `red-head`, `ci-red-inherited`, `code-red`, `required-red`, `inherited-red`, `self-test-red`, `ci-unread`) → `ci-red`; conflict spellings (`merge-conflict`, `main-conflict`, `merge-resolution`) → `conflict`. Folded by `parseVerdict`, `mechanical_block`, `policy_lint.mjs`, and `review_strength.py` (drop `tests-red` from `REAL_EXTRA` once folded). Extend `N-vocabulary-drift` barrier: self-test scans `review_packet.py`'s emitted prefixes (`SIGNALS` + `introduced-red`) to confirm each is taught or aliased.
- **P847 (`review_packet.py` carry tree)**: Add `--extra-ref <sha>` to `tools/audit/carry_audit.py` `check` CLI (wiring already-implemented `load_dests(..., extra_ref=...)` at line `545`/`576`); `review_packet.py:886` passes `--extra-ref <head>` so PR-added `dev/programme/carries/carry-<N>.json` resolves without false `no owner`. Also paginate `review_packet.py:315` (`check-runs`).
- **FG-5 (`admit_add` & train skip)**: `merge_train.py:5688` `admit_add` calls `Train.readiness(..., "train")` (returning early on `DIRTY` / `red-introduced` / unresolved `git merge-tree` conflict; clean `claimnotes`-only conflicts remain eligible for `merge-main` bot / recarry).

## 4. Alternatives considered and rejected

1. **Patch `bus.sh` and `merge_train.py` directly without extending `head_ready.py`**: loses on card L5 (`bus.sh` 10 changes, `merge_train.py` 17) and duplicates the `ciproxy` precedence rule between `review_gate`, `post_verdict`, `admit_add`, and `agy_cloud_admin_merge.py` — recreating the `#3379` / P834 split.
2. **File-disjointness carry (`orchestrator.md` section 11 option)**: measured in `R11-FRICTION-HEAD-MOVED.md` section 3/5; skips 11 `merge` turns but passes 6 blocked heads (4 red, 2 `introduced-red`, non-required so the merge gate would not stop them). Rejected on evidence.
3. **Hold every dispatch until all CI units conclude**: adds up to 22.8 min median × 28.7 dispatches/cycle = 654 min/cycle against a 108 min/cycle defect (`R11-FRICTION-RED-AT-REVIEW.md` section 5). Rejected.
4. **Include `tests / mutation` in `review`-stage gating set**: `--mutation-arm` held 1/20 healthy merge controls (`#3869`, `r11-tests-red-at-review.md:146-150`). Rejected.
5. **Post-time refusal of untaught verdict words instead of read-time aliasing**: would discard valid evidence with a full 40-hex head SHA (`web-fix-wave.js:288-306`) and strand cloud reviewers. Aliasing folds without losing evidence.

## 5. Sibling sites (enumerated by command)

Command run at `80bd02f88e`:
`git grep -n -E 'head_ready|merge_train\.py["\x27, ]+classify|review_carry\.py|bot_paths|bot_author|MECHANICAL_CLASSES|VERDICT_CLASSES|VERDICT_CLAUSES|CI-RECEIPT\.md|probe/ci-' -- tools/ .claude/workflows/ dev/governance/ | grep -v 'self-test\|selftest\|_test'`

- **Covered in implementation**: `tools/audit/seat/head_ready.py` (decision + JSON schema), `tools/audit/seat/merge_train.py:443,633,808,2935-3016,4860-4912,5688-5748` (`readiness_facts`, `classify_cmd --json`, `admit`, `admit_add`), `tools/audit/seat/bus.sh:210-250,601-659,671-684,723-758,791-922` (`review_gate`, `post_verdict` C8, `train_add`, `mechanical_block`, `dispatch`), `tools/audit/seat/review_packet.py:205-255,305-321,886` (`--json`, pagination, `--extra-ref`), `tools/audit/seat/agy_cloud_admin_merge.py:70-159` (shared `parse_ci_receipt` + carried ancestor receipt), `tools/audit/seat/review_carry.py` (exposes `classify` reuse for receipt carry), `tools/pr/app_approve.sh:248-261,510-542` (`tests/closures_recorded/` gap), `tools/audit/carry_audit.py:1003` (`--extra-ref`), `.claude/workflows/web-fix-wave.js:215-330` (`introduced-red` + alias literal), `tools/audit/seat/review_strength.py:120-128,209-231`, `tools/policy/policy_lint.mjs:2608-2660` (read alias literal), `tools/audit/seat/cloud_dispatch.py:325` (P835 shadow poll hook), `dev/governance/roles/fixer.md` (add `introduced-red` to mechanical-only paragraph).
- **Verified unchanged / out of scope**: `tools/audit/seat/merge_pr.sh:547` (already calls `--stage merge`; gains JSON/ciproxy consistency automatically), `tools/audit/seat/orchestrator_tick.py:1251` (already calls `Train.readiness_facts`), `tools/audit/seat/ledger.py:811-842` (consumes `head_ready.Answer`), `tools/audit/seat/cloud_relay.sh:288` (add `--stage verdict` to stop scraping plain `classify`, optional follow-up if churn exceeds M/L), `tools/audit/seat/postmerge.py:46` (`classify --main`, main's push run only, no ciproxy), `tools/audit/seat/proof_watch.py:229,247` (watches one named GitHub check), `tools/audit/seat/ci-watch.sh:34` (plain deferral wait).
- **No D12 product setups**: instrument-only group; null control is unconfigured `probe/ci-*` (zero receipts) behaving identically to GitHub-only `head_ready.py` today.

## 6. Evidence & test plan (by file)

1. **`tools/audit/seat/head_ready.py --self-test`** (plus `tests/entities.py`): matrix over `(gh ∈ {green, pending, red-intro, red-inh, absent, unread}) × (ciproxy ∈ {none, pass, fail, pass-non-gate-only, invalid}) × (stage ∈ STAGES)`, verifying JSON schema, exit codes, `#4301` null control (GH `green` + ciproxy `fail` → `not-ready`), `#4295/#4298/#4308/#4314` case (GH `pending` + ciproxy `pass` → `ready` at `review`/`verdict`), and non-required-only red dispatching (P836).
2. **`tools/audit/seat/merge_train.py --self-test`**: `readiness_facts` passes `gating_names(req)` minus `{RAISE_GATE, tests / mutation}` at `review`/`verdict` (fails on `#3866`/`#3838` `tests / fast`, passes on `#3869` `tests / mutation`); `admit_add` refuses `DIRTY` / `red-introduced`; carried receipt skips on `VERSION` bump when claims exist (P844) and refuses missing mutation coverage on `custom_components/` diffs (P843).
3. **`tools/audit/seat/bus.sh --self-test`**: `review_gate` reads JSON and maps `not-ready` → rc `5` naming unit+source; `dispatch` writes `MINT-REFUSED` on `review_packet` rc `1` (P833), writes `carry-shadow.jsonl` without altering `$S/dispatched` (P837), keeps `MINT-UNFIRED` visible (P847); `mechanical_block` returns `0` on `#3907`'s `introduced-red` block and `1` on `class-open` at round 3+ (P838).
4. **`tools/audit/seat/agy_cloud_admin_merge.py --self-test`**: accepts carried ancestor `probe/ci-<pr>-<anc8>` when `review_carry.py` returns `CARRY` (`#4347` control), refuses `FRESH-REVIEW` (`#4352` control) and invalid/non-gate-only receipts.
5. **`tools/pr/app_approve.sh` / `tools/audit/seat/review_carry.py --self-test`**: adds `ci: re-record closures` covering `tests/closures_recorded/<script>.json` (positive) and wrong author / rewritten existing row (negative).
6. **`tools/audit/carry_audit.py --self-test` + `tools/audit/seat/review_packet.py --self-test`**: `--extra-ref <head>` resolves PR-added `carry-4001.json` (`#4330` case), still refuses absent carry file; `review_packet.py` pagination test with >100 check runs; `N-vocabulary-drift` scan over `SIGNALS` + `introduced-red`.
7. **Shadow acceptance**: P835 shadow log on 20 dispatches (fires on a `red-timing.txt` in-flight red, silent on green); P837 shadow rows for 1 week before round-12 end triage rules routing.
8. **Mutation targets**: flip P834 precedence (GH `green` beating ciproxy `fail`), drop `gating_names` in `readiness_facts`, omit `--extra-ref` in `review_packet.py`, drop `introduced-red` from alias/mechanical set, allow `tests/mutation_ledger/` rewrite in `app_approve.sh` — each must fail its targeted self-test. No golden fixtures move.

## 7. Implementation plan, hot files, risk & rollback

- **Recommended split (2 PRs, fits `size=L`, avoids coupling `@tvofi` policy paths with seat tooling)**:
  - **PR 1 (policy / CODEOWNERS-gated, small)**: `.claude/workflows/web-fix-wave.js` (`introduced-red` + alias literal), `dev/governance/roles/fixer.md` (mechanical-only paragraph), `tools/audit/carry_audit.py` (`--extra-ref` CLI flag), `tools/policy/policy_lint.mjs`, `tools/audit/seat/review_strength.py`, `tools/policy/check-wave-script.mjs`.
  - **PR 2 (readiness engine & callers, unowned)**: `tools/audit/seat/head_ready.py`, `tools/pr/app_approve.sh` (`closures_recorded/`), `tools/audit/seat/review_carry.py`, `tools/audit/seat/merge_train.py`, `tools/audit/seat/bus.sh`, `tools/audit/seat/review_packet.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/cloud_dispatch.py` (shadow poll).
- **Hot files**: `tools/audit/seat/bus.sh`, `tools/audit/seat/merge_train.py`, `tools/audit/seat/cloud_relay.sh` — coordinate with `R12-INSTR-PREPR-SIMPLIFY` (no overlap expected unless `cloud_relay.sh` is touched) and `R12-INSTR-OWED-LINES` (no overlap). No `*_budgets.json` file names any primary file here.
- **Risk & rollback**: primary risk is a false `PASS` from a stale/partial `ciproxy` receipt letting an unverified head dispatch or merge. Mitigations: fail-closed parser, gate-leg-only interim rule, P843/P844 preconditions, P834 FAIL-veto, and P835 shadow-first. Rollback is reverting PR 2 (or setting an env flag to ignore `probe/ci-*` receipts while preserving JSON `--stage` reads) — no migration or state-file format change (both new ledgers are append-only).

## 8. Owner decisions & `CODEOWNERS` paths

- **Code-owned paths requiring `@tvofi` approving review (`.github/CODEOWNERS`)**:
  - `.github/CODEOWNERS:114` — `tools/audit/carry_audit.py` (PR 1: `--extra-ref` CLI flag)
  - `.github/CODEOWNERS:159` — `.claude/workflows/web-fix-wave.js` (PR 1: `introduced-red` + alias literal)
  - `.github/CODEOWNERS:58` — `dev/governance/roles/fixer.md` (PR 1: mechanical-only paragraph; `fix-review.md` only if P835 early-return exits shadow)
- **Open owner rulings referenced (not settled by this design)**:
  1. `head_ready.py` row `inherited-named` (`decision: owner`, currently refuses at all stages until recorded in `dev/programme/RULINGS.md`).
  2. Whether a `ciproxy` receipt survives `ci: re-record closures` unconditionally or only when diff scope is unchanged (this design defaults fail-closed: only when unchanged).
  3. Whether P835 transitions from shadow logging to posting `ci-red` early returns after its 20-dispatch shadow run, and whether P837 transitions from shadow logging to automatic carry routing after 1 week.
  4. Whether `cloud_dispatch.py` / out-of-tree mint loop owns the 5-min `MINT-UNFIRED` alarm timer (in-tree emits ledger state; out-of-tree timer reads it).
- **Non-blocking carry notes**: `Carry: R12-DESIGN-REVIEW-READINESS (P835 shadow 20-dispatch verification)`; `Carry: R12-DESIGN-REVIEW-READINESS (P837 1-week carry-shadow review)`; `Carry: dismissed: interim rule keeps ciproxy self-test leg excluded (P810, P848)`.
- **Handoff**: seat token count not reported by harness.
