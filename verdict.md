Fix review: merge 03573d8a69f03404e044713e89a3947da01d8f58

bus-nonce: 9ecd7ed079e4efbe8df653e7d110e280

Round: first review (full scope, no earlier reviewed head). The diff touches only tools/audit/seat/ (churn_guard.py, its self-test and its instrument doc) and one delivery line. Nothing under custom_components/ or www/, so the D12 combination matrix (owner order) is not reached, and the kernel run does not apply.

## Evidence

- RESULT head: the live PR head (REST pulls/4191) is 03573d8a69f03404e044713e89a3947da01d8f58, the SHA I measured. The body's `## Head` section explains why it measured at 6e002f13 (same code, plus a clean main merge). I re-took every figure myself at 03573d8a.
- RESULT CI: `merge_train.py classify 03573d8a… --pr 4191` gives `GREEN 03573d8a69f03404e044713e89a3947da01d8f58 pending: none red: none`, rc 0 (ev/classify-1.txt, ev/classify-final.txt). The packet's `tests / nightly-status` failure is outside `merge_train.py owed-reds`, so no answer is owed and it blocks nothing. The packet's head-ready refusal was a GraphQL 403 on this host; classify read the head over REST.
- RESULT merge: `git merge-tree --write-tree origin/main 03573d8a…` rc 0, no conflict (ev/merge_tree.txt).
- RESULT self-test at the head: `churn_guard self-test: 159 checks, 0 failed`. The six in-tree mutants (rate_classify, rate_reset_arith, rate_held, rate_held_boundary, rate_cleared, rate_persisted) are each killed by their named case.
- RESULT failing-first: the head's self-test against origin/main's churn_guard.py (full `git archive` of the head with that one file swapped) gives `159 checks, 18 failed`: 12 back-off cases plus 6 mutant sites absent, as the body states (ev/failing_first_full.txt).
- RESULT reviewer mutants, my own, against the head's churn_guard.py (ev/reviewer_mutants.txt), 10 drawn, 10 killed:
  - the `refused` call dropped from gh_pages: 10 failed
  - the RateLimited handler deleted: 11 failed
  - the success-path `save` dropped: 4 failed
  - the not_before write dropped: 10 failed
  - the held path or the rate-limited path returning 0: 3 failed each
  - `until = now + 2*wait`: 4 failed
  - RateLimited no longer an Unreadable: crash
  - the UTC format losing its Z: 6 failed
  - `pop(NOT_BEFORE, 0)`: killed only by the in-tree harness's site-presence check. It behaves the same as the head's `now` default (no clock is below 0), which is exactly the equivalence the body discloses for its earlier survivor.
- RESULT vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. tools/ is outside the probe's production set, so the reviewer mutants above carry the mutation proof (ev/vacuous_probe.txt).
- RESULT null control: `churn_guard.py replay --fixture tools/audit/seat/fixtures/churn_3907` at origin/main's tree and at the head is identical at 2026-12-04T21:00:00Z (2 lines, sha1 cdc3005f07f6) and at 2026-12-05T19:55:00Z (2 lines, sha1 8f3e122d5dc0). Both match the body's figures (ev/null_control_replay.txt). The non-refusal null cases (a permission 403, a 404, a 502, a transport error, no output, and an rc 0 body quoting a status line) are in the green self-test.
- RESULT predicate domain: `gh_read.refusal_wait` gives None unless a 429 or a rate-limit 403 status line is present. GH_STATUS is anchored with `^…$`, so a compact JSON page cannot match it, and gh_pages calling it on rc 0 output reads nothing extra.
- RESULT versions: `git diff` merge-base…head over VERSION, the manifest and RELEASE_NOTES.md is empty (ev/version_untouched.txt).
- RESULT class: the body names its rule, `grep -rn -E "rate_limit|RateLimited|rate_wait|below_floor|X-RateLimit" tools/audit/seat tools/ci`, and dispositions each seam it returns. churn_guard was the one unguarded reader, and this diff closes it.
- RESULT figures I did not re-take: the scratch `calls_probe.py` reads-per-pass figures (the builder's own one-off driver, not tracked). The same behaviour (two calls, then zero on the held pass) is pinned by the self-test cases I ran, so I verified the behaviour, not that driver's printed numbers. The structure and archscore figures I took from CI's green `gate` and `arch-score` runs, not a re-run.
- RESULT harness: no finder's harness is named (a carry item, b3addf43). The fixer's in-tree self-test is the harness, disclosed as the fixer's.
- RESULT comms: seat_comms.sh init and the heartbeat ran; no inbox command was received.

## Findings

none
