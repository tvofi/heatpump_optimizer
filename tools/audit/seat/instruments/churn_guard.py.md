# `churn_guard.py`

- `churn_guard.py` — the loop detector over every open pull request
  (R11-CHURN-GUARD, design `design/r11-churn-guard` f47e3a54). `scan --repo O/R
  --checkout DIR --memory FILE [--roster-ref REF]` reads one open-pull-request
  list, one fetch of each `refs/pull/<n>/head`, each existing `verdict/<n>` and
  main into `refs/churn/`, the failed check-runs of each main merge in the window
  (cached by sha once every run completed), `merge_train.py owed-reds`, and the
  round roster through `roster_lib` (cp is its open critical path); no host path. It
  counts, per pull request, from `max(created_at, now - 72 h)`: B72 (3 blocked
  verdicts), B24 (2 of one class in 24 h), H72 (15 pushes, commits within
  `PUSH_GAP_S` = 600 s one push), RR (3 main merges red on an owed `tests / ` or
  `governance / ` job, less `tests / mutation` and `gate`, or named by a blocked
  verdict) and LV (the newest merge verdict off the live head, 6 h old). Score
  `30 cp + 10 cp-dependents + 3 other dependents + 2 held` (cp is
  `roster_lib.dispatch_rank <= RANK_TOP`; held counts open pull requests sharing a
  `hot_files` basename no `merge=<driver>` resolves: a bare `merge`, `-merge`,
  `merge=`, `merge=text` and `merge=binary` resolve nothing, so they hold). Prints `LEVEL CHURN[-CP] ...`
  for every flagged pull request (the beat `churn` row's level, owed through
  `owed_unactioned.py --churn` until `DISPOSED CHURN <UTC> #<n> <head8> ep=<k>
  [ttl=<h>] <action>`), and the transitions `CHURN[-CP]` (new key, or a new
  `REMIND_S` = 6 h bucket as `remind=<k>`), `CHURN-CLEAR` and `CHURN-ACT`, each
  unique by its episode `ep=<k>`. On a CHURN-CP line whose newest verdict is
  `merge <live head>`, with no open `train-stop` (`merge_train.open_train_stops`)
  and a live train (`merge_train.live_train_dir`), it runs `train.sh add <n>
  <head> --front --only --state-dir <live> --checkout <checkout>` once per (n,
  head) that returned rc 0; otherwise the tail `front-owed <why>` (`train-stop`,
  `ledger-unreadable`, `no-live-train`, `add-rc<k>`). It never writes the relay's
  handoff hold: a CHURN-CP MAIN-ABSORB line carries `hold-owed` and the
  orchestrator decides. ci_priority.py's `cp-hotfix` tier agrees with its cp on
  every rostered group; the one difference, a critical-path id the roster does not
  hold, is RANK_TOP here and not cp-hotfix there, and the guard follows
  `dispatch_rank` (the gate's definition). Exit 2 with exactly one `churn:
  UNREADABLE <what>` line, no memory written, on any failed read (`owed-reds` rc
  2 included: RR is never silently 0). A gh read refused for its rate limit (a 429, or a 403 naming one: `gh_read.refusal_wait`, its reset from the response or the free `rate_limit`, 60 s for a secondary limit) ends the pass at that read with the same one line, `<what>: rate limited, no read before <UTC>`, and writes only `not_before` into the memory; each pass before it prints `churn: UNREADABLE held: rate limited, no read before <UTC>` and makes no read (R11-CI-RATE-BUDGET-P2). No caller loops in-process, so nothing sleeps: the beat row's next 900 s pass is the retry. Limits: H72 counts only commits that
  survive on the live head, so a force-push that rewrites history lowers it (the
  activity API counts pushes exactly, #4067 12 there against 14 at 600 s, but
  cannot replay and costs a read per pull request); the exposed CHURN-CP set is
  `S/digest/jobs/churn`. `replay --fixture fixtures/churn_3907 --now ISO` runs the
  rules on the frozen world (#3907 at 2026-12-04T21:00Z fires CHURN-CP
  MAIN-ABSORB with RR 3 and LV 909299b6; #4106 at 2026-12-05T19:55Z is silent).
  `--self-test` (`churn_guard_selftest.py`, run by governance.yml's
  gantt-and-verdict-audit step) drives each rule at its threshold and one under,
  the null set, the perturbations, emission, every action precondition, the reader
  over a throwaway origin, and one mutant per decided site.
