Fix review: merge 03121cd410c675cfe5d991e662025dfac1805269

bus-nonce: d74f256b5bd69286b0455f4760b86384
pending-ci: gate

Round: 3 (delta review over `42d95295b485513948b08af6cdc625ba4ade8769`; detached worktrees at the head).

The round 2 block is resolved: `%`, `[` and `]` runs are linear in both readers, the matched language is unchanged, and the new probe fails when either past defect is restored. The round 2 finding on the thin JavaScript margin is resolved too: the probe now runs 60000 characters against a 250 ms CPU limit.

## Findings

- The backtracking probe does not reach one quadratic shape, so its claim to cover a new construct is wider than what it does. A repeated class preceded by a literal the class also accepts, under a greedy scan, is missed: `^x:[^\r\n]*foo[a-z]*@` on a run of `foo` costs 100, 395 and 1673 ms at 20000, 40000 and 80000 characters, and `_slow_cases` returns nothing for it over 166 cases. The units are single characters, pairs of kinds and the whole lead, never the literal alone. No current `ATTRIBUTION` expression has this shape, and the reviewer's fuzz below, which repeats such literals, finds no slow input.
  Carry: dismissed: non-blocking instrument limit with no live instance in either reader; relevant only if a later expression puts a repeated class behind such a literal.

## Evidence

- RESULT scope: the delta touches `tools/audit/seat/ref_privacy.py`, its instrument note and `tools/policy/policy_lint.mjs`; the head's merge commit adds nothing beyond its two parents. Not widened: there is no `custom_components/` delta.
- RESULT timing, Python CPU at 20000 characters, round 2 head against this head: `%` 1087.1 to 12.5 ms, `[` 1349.7 to 12.4 ms, `]` 1402.7 to 13.0 ms, `%a` 701.4 to 7.2 ms; space control 19.5 to 19.8 ms. At 60000 this head takes 37 to 38 ms on the three single-character runs.
- RESULT timing, JavaScript wall at 60000 characters: `[` 2179.3 to 0.8 ms; `%` 0.6 ms at this head.
- RESULT language preserved, Python: `RESULT equiv N=1970500 hits=508454 differ=0` (seed 77). JavaScript: `RESULT equiv-js N=14389386 hits=4506023 differ=0`.
- RESULT mutation: removing the new lookbehind fails the self-test in Python (`157 checks, 1 failed`, unit `a%`) and in JavaScript (`FIXTURE VACUOUS`, 793 ms against 250 ms). Restoring the round 1 shared whitespace fails both as well (Python unit space; JavaScript 16712 ms).
- RESULT fuzz, independent of the PR's walk: Python 17382 inputs, 0 at or over 250 ms, worst 24.0 ms; JavaScript 127738 inputs, 0 slow, worst 16.4 ms. Control on the round 2 head: 69 of 5251 slow, worst 1389.0 ms.
- RESULT walk parity: the Python and JavaScript walks derive the same 1268 cases (172, 11, 882, 203), 0 differing.
- RESULT probe cost, JavaScript child: 424 ms CPU, against its 60 s timeout.
- RESULT ref_privacy: self-test `157 checks, 0 failed`; `--check` 34 files with a push site, 13 guarded, 580 lines judged, 0 refused.
- RESULT agreement: `divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`, restore 28 of 28; self-tests 7 checks with 0 failed, and 233 of 233 probes held.
- RESULT policy_lint self-test: 0 errors across 58 policy files; `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`.
- RESULT structure: `STRUCTURE RATCHET PASSED`.
- RESULT merge-tree against `origin/main` `733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0`: clean, tree `e1e41de241963fe5b8fb2244958bc753b4847d7c`.
- RESULT version, notes, golden, closure and budget files: untouched by the PR.
- RESULT CI: `WAIT 03121cd410c675cfe5d991e662025dfac1805269 pending: gate red: none` at 09:29:34 UTC, after about 28 minutes of polling. The required `gate` job is still queued in re-run attempt 2 of runs 51245552004 and 51287802098.
- RESULT scoped checks, run here: `tests/class_ratchet.py` exits 0 (`classes=14 controls_run=11 void=2 failed=0`).
- Not re-taken: the body's 91-mutant table (73 killed, 18 survived) and its base-column timings. `tests/entities.py` did not finish here (cut at 200 s, then still running when this verdict was written, with no result read); CI's `tests / fast` lanes, which passed at this head, are the evidence for it.
- The packet printed a `head-ready` refusal (GitHub GraphQL is unavailable in this seat) and a `red-unanswered` one for a `pr-contract` run that was cancelled, not failed. The classifier's answer is the one used.
- The probes under `ev/` are reviewer-built, not a finder's harness; the packet names none.

Posting note (dispatch seat): the stand-in ciproxy/4834-03121cd4 is PASS at this exact head; GitHub gate runs there are stale or cancelled by the programme's own queue rule.
