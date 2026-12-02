R11-CARRY-LOOP-LEDGER: the gate-reds read of `tools/audit/seat/loop_ledger.py` tells a red cleared by a re-judging run at the same head from one cleared by a re-run, and each of the group's five carries is built or discharged on a recorded ruling.

**Built (Carry 2 and Carry 4, items b812bd42 and 5fb56126).** Re-measured at the merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc: `.github/workflows/ci.yml`'s `on:` still lists `pull_request` types `edited` and `labeled` and `pull_request_review`, and its `run-name` writes the run's kind (`code`, `edit`, `label`, `kernel-points`, `review`) into `display_title`, so the carry reproduces and its split is buildable. `round_metrics.fetch_runs` now caches `display_title` as `title` on each `ci_runs.json` row. `loop_ledger.gate_reds`' cause takes the first later green run at the red's `head_sha` and reads its kind through `gate.parse_title` (the existing parser, `tools/ci/prelude.py`'s, re-exported by `gate.py`): `code` reads `external` as before; any other kind re-judged the head and changed no tree, so it reads the row's own pull request `#<pr>` (unread when no run at the head names one); a title that does not parse reads `unread`. The rule matches prelude's own `kind != "code"` split. The instrument page's limit sentence ("a red cleared by a body edit or a review at the same head reads `external`") is deleted and its cause rule rewritten; the script docstring's `external` line likewise.

**Discharged by a recorded ruling (Carry 1 and Carry 3's departure, items 4b4efd12 and a2d06372's last clause).** The departures carried as awaiting the orchestrator's ruling were ruled: `refs/heads/inbox/r11-pre-no-read-builders` 6aeb520723d8a5319302172f0754d6c685e8e2de, INBOX line 1, `RULING` under mandate 6893738184, accepts all six #3696 departures, including (5) "product/machinery column reading unread on non-push runs (pr vs pr-cc not derivable from ci_runs.json rows)". #3696's merged body records the same ("None awaits a ruling").

**Carry 0 and the rest of carry 3 (items 6889317b, a2d06372).** The push half is on main at the merge base: `gate_reds` applies `gate.status(..., "push")` to a push run's red attempt (self-test check `reds: a push run's row prints gate.status's pair over the red attempt's own jobs`). The non-push half — grading `pr`/`pr-cc` rows — is refused by ruling (5) above: `pr` against `pr-cc` is `gate.reaches_custom_components`, a three-dot diff of the pull request's head no cached row holds; the cached `title` added here names the pull request, not that diff. The brief's null control is added: a machinery-only red on a push run lands in the column's machinery verdict and the summary's machinery count, never the product's.

## Head

b20a7ac021a1fa6dc49641cb48f519a2c79af46e, cut from origin/main 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc (merge base); measured 2026-12-02 UTC.

## Mutation proof

Production lines deleted: the kind branch of `gate_reds`' cause (from `kind = (_gate().parse_title` through `if k is not None else (UNREAD, ...)`, replaced by the base's `return "external", "another run at the head went green"`), then `python3 -I tools/audit/seat/loop_ledger.py --self-test --no-mutants`; restored after:

```
FAIL  reds: a red cleared at its head by a later edit run reads its own pull request, never external
FAIL  reds: a red cleared at its head by a later label run reads its own pull request, never external
FAIL  reds: a red cleared at its head by a later kernel-points run reads its own pull request, never external
FAIL  reds: a red cleared at its head by a later review run reads its own pull request, never external
FAIL  reds: the first later green at the head decides its kind: an edit before a code run reads the pull request
FAIL  reds: a re-judging green at a head naming no pull request reads unread
FAIL  reds: a green at the head whose title None does not parse reads unread, never external
FAIL  reds: a green at the head whose title 'Merge branch x' does not parse reads unread, never external
FAIL  reds: a green at the head whose title 'CI code pr=5' does not parse reads unread, never external
loop_ledger self-test: 9 failed
```

Production line deleted: `, "title": r.get("display_title")` in `round_metrics.fetch_runs`, then `python3 -I tools/audit/seat/round_metrics.py --self-test`; restored after:

```
FAIL producer: ci_runs.json keeps head_sha, event, head_branch, the first pull request's number and the run's title
FAIL producer: a run listed with no head_sha, no pull request and no title keeps each null
```

The in-tree `MUTANTS` table gains five rows (`clearing run kind code`, `clearing run title unread`, `clearing run first green`, `re-judged head names a pull request`, and `clearing run same head` re-needled); `python3 -I tools/audit/seat/loop_ledger.py --self-test` prints `loop_ledger self-test: 0 failed` with every row killed.

## Null control

On the unmodified tree's rule, a `code` green at the head still reads `external`: the base's check `reds: a red and a later green run at one head_sha reads external` passes unchanged, and the new `NULL reds: a code run before an edit run at the head reads external, never the pull request` passes at the head. The machinery-only plant `NULL reds: a machinery-only red lands in the column's machinery verdict and the summary's machinery count, never the product's` reads `product green, machinery red` and `product red 0, machinery red 1 of 1 push reds`.

## Figures

- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: SCOPED -- 0 script(s) run, 37 scoped out`, four changed files, all under `tools/audit/seat/`; `scope.run` empty. The instrument self-tests above are what the diff reaches.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, no budget moved.
- `python3 -I tools/audit/seat/loop_ledger.py --self-test`: `loop_ledger self-test: 0 failed` (mutants included).
- `python3 -I tools/audit/seat/round_metrics.py --self-test`: `round_metrics self-test: ok (with mutants)`.
- Seam enumeration for the kind split: the set of `run-name` kinds is `prelude.derive`'s return arms (`tools/ci/prelude.py`, `derive`): `review`, `kernel-points`, `label`, `edit`, `code`; each non-`code` kind is driven by the self-test loop over `("edit", "label", "kernel-points", "review")`, `code` by the null control, and the unparseable domain by three titles (`None`, a non-`CI` title, a `CI` title with too few fields).

## Red checks

- `governance / policy-docs` (prepr.sh step `machinery ratchet`): inherited from main, not this diff. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` refuses only its target, `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`, a schedule over main's first-parent merges since the anchor in `dev/governance/config/machinery_target_budgets.json` that binds every non-production candidate; no change to this diff moves it. PR #4012's re-anchor clears it. Every other prepr step passed at this head.

## Forward-carry

none

## Friction

none
