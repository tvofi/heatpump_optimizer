Fix review: blocked f8be1fd20f15cd2b0fd1ec0ef121188c5df45a7d mutation-vacuous: B-band-all, B-mean, derive-fallback-empty, B-lo-strict, B-hi-strict, B-band-lo-incl, gap-ge-gt, A-below-lte, centre-nosqrt2, cut-drop, drift-null-1

bus-nonce: 011e1e98faa029f75c50be3f9df1bdb5

## Block

Round 1. Every mutant the body names is killed, but `cycle_cost:supersession` does not pin the per-class bound that (B) is about. Run at this head, `controls()` reads `RED []` under each of these one-site mutants of `superseded_jobs` / `derive_cost_classes` in `tests/replay.py`:

- B-band-all: `vals = [value(t) for t in post if lo <= t[1][0] < hi]` -> `vals = [value(t) for t in post]`. Post jobs are pooled across bound classes, and nothing goes red. The constructed table cannot tell the two apart: A's post set {p1, p2} and the pooled {p1..p4} share min 1.3 and max 1.9. The mutant changes the PR's own figure. The harness `r11_replay_cost_class_rule.py` on the union (sha1 7a78ca3936cb) reads ref47 2.5006 under the mutant instead of the claimed 2.7567, because ref47 is no longer superseded. The design's "bounded per class" property is therefore unpinned.
- B-mean: geometric midpoint -> arithmetic `(min+max)/2`. It survives on the constructed table: A's arithmetic midpoint is 1.6, still inside A's [1.0, 1.6], and B's two post values are equal. The union figures do not move. The body states "geometric midpoint" as the rule, and no check holds it.
- derive-fallback-empty: drop `or [((r, lr), a) for _, (r, lr), a in g]`. A final class whose jobs are all superseded then has no kept rows, and `cost_centre` would take `min()` of an empty list. No control builds that case. "a class with none keeps all" is untested.

Remedy: extend the constructed table so the bound classes' post sets differ in extreme values, give one class a post spread whose arithmetic midpoint falls outside the span and whose geometric midpoint falls inside, and add a final class whose every job is superseded. Then re-run these mutants.

## Findings

- Survivors judged equivalent or measure-zero, listed for completeness (survivor_list), each `RED []`. A-below-lte (`<` -> `<=` on the lowest edge): equivalent, because `runner_class` owns ref == lo. centre-nosqrt2: equivalent, since `COST_DETECTION = 2.0`. cut-drop: a driver error that adds an unread key, not a mutant. gap-ge-gt: a refactored base line, `>=` at base; the data holds no step of exactly 2.0. B-lo-strict, B-hi-strict and B-band-lo-incl: float-equality boundaries. drift-null-1: `COST_DRIFT_NULL = 1.0` still passes, because a must-pass null cannot detect a smaller constant. Carry: dismissed: equivalent or boundary mutants, no defect
- Note: harness-provenance: `dev/audit/harnesses/r11_replay_cost_class_rule.py` is added by this pull request. It is the builder's instrument, not a finder's (fix-review.md step 9). It was run as given, and the packet reads "Finder's harness: none named". Carry: dismissed: disclosure, not a defect

## Evidence

- Mutation driver `ev/mutant_driver.py`, output `ev/mutants.log`: one-site replacements of `tests/replay.py` in a worktree at the head, each scored by `controls()` (`ev/controls_driver.py`). Killed: A-max, A-below-last, B-inside-always (m1), B-never, B-bound-all (m2), B-module-anchor (m5), B-post-strict and B-pre-incl (m7 both), B-earliest-anchor (class_rule), B-metric-fixed, derive-keep-all, offenders-keep-all, bands-widen, cut-factor, budget-ref53 and notice-class. A-above-strict and A-above-none crash `controls()` with KeyError, which counts as killed.
- The unmutated head reads `controls()` `RED []`, 20 cycle_cost of 46 controls. The supersession detail is `superseded ['a1', 'a2']`, and the null 127046649273 reads pass/pass/`cpu_ratio 3.121 over its budget 2.312`.
- Harness both ends on the union (987 lines including the header, sha1 7a78ca3936cb; harness sha1 2ae2301d1bbe). Base 7c4763c024: blind 19 (ref30 8/105, ref53 11/11), draw_offenders 10, ref47 2.5006. Head: blind 2 (ref30 2/105), draw_offenders 8, budgets ref30 2.4709 / ref38 2.3918 / ref40 2.9145 / ref47 2.7567 / ref53 1.4361. The null at both ends reads pass/pass/caught. Every body figure re-derives.
- (C) check: each synthetic budget equals base x 1.0912 within 1.2e-4 (max deviation 0.00011, 4-decimal re-derivation). `class_rule` is green at the head and red under cut-factor 1.09 and under ref53 reset to 1.316, so the budgets are derived, not typed.
- vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- `git merge-tree --write-tree origin/main f8be1fd2…` exits 0. VERSION, the manifest, RELEASE_NOTES, `custom_components/` and `tests/golden/` are untouched in the three-dot diff, so no D12 axis is reached.
- CI: classify printed `WAIT ... pending: gate red: none` throughout (`ev/classify_poll.log`). The `gate` failure is "run(s) [49877014233] at this head are still being judged", with tests / coverage in progress. `tests / nightly-status` is red, outside the owed-reds set. This verdict blocks on tests, not CI.
