# Round 12 plan: decision cards for the eight deferrals (revision 1)

There are three cards covering eight issues. Each card states the options, the file or
setting each option moves, the cost, and a null control. No card is applied until the
owner rules on it. Costs are replan.py's duration bases from `PROJECTION-draft.json`,
using durations blob `d6ece5958f`: "S/instrument: 12.4 h + 1.40 extra rounds" and
"M/instrument: 18 h + 2.26 extra rounds". These are model hours, not measurements of
these changes. Each issue is re-verified at `<BASE>` like every intake issue. An issue
that reads NOT-REPRODUCED closes and leaves its card.

## C1. Archscore counter blind spots: #4675, #4678, #4679, #4680, #4681, #4682 (ADR-R12-021)

- Moves: `tools/audit/archscore/metrics/` (the counters for `unread_private_globals`,
  `hub_solve_writes`, `untyped_payload_keys`, `family_splits`, `unused_boundary_imports`
  and `card_dead_definitions`). Weights and calibration are unchanged in every option.
- Options:
  1. **(recommended)** One group, R13-ARCHSCORE-COUNTERS, size M, built as the first group
     after round 12's end-to-end reading (`plan_audit.py end-to-end`), before round 13's
     fork. Round 12 is read by one scorer, and round 13's fork by the corrected one.
  2. Build in round 12 after the last production merge and before the stamp. The round's
     end-to-end dS is then read by a scorer that changed inside the round. The ledger
     must re-run `score.py --diff <BASE> <head>` with the pre-change scorer.
  3. Do not build. The blind spots stay, and every later dS reads through them.
- Cost: option 1 or 2 is one M instrument group, 18 h plus 2.26 extra review rounds by the
  model. Each counter that sees more raises its metric, so the fork and head both move.
  Option 1 places that step between rounds.
- Null control: for each counter, a planted spelling the finding names reads 0 before the
  fix and 1 after. A spelling the counter already sees reads the same count before and
  after. The fork vector, read once by the old counter and once by the new, differs only
  in the metrics whose spellings were added.
- Destination: round 13's start (option 1).

## C2. Main commits without a pull request: #4609 (Scorecard Code-Review 0)

- Moves: the stamp and record push path (`tools/release/stamp.py --push --push-key`, the
  record beats). That path is CLAUDE.md "Identity" policy: stamps push over the deploy
  key.
- Options:
  1. **(recommended)** Keep direct stamp and record pushes. Record the exemption in a
     Scorecard configuration or a documented exception. The finding's count stays as it
     is, and the exception names each commit class.
  2. Route stamps and records through pull requests by the App identity. Each stamp then
     waits on a review and a gate.
  3. Route record commits only through pull requests, and keep stamps direct.
- Cost: option 1 is one S change, 12.4 h plus 1.40 rounds by the model, and a policy
  review. Options 2 and 3 add one pull-request cycle per stamp or record batch. The
  count of stamps and record batches per round, which sets that cost, is unmeasured. It
  is read by `git log --first-parent origin/main --since=<round start>` filtered on
  author, at `<BASE>`.
- Null control: over the last 30 main commits, the finding counts 11 without a pull
  request. Under option 1, every one of the 11 falls in an exempt class (stamp or
  record). A planted direct push by any other identity still counts.
- Destination: **round 13**. The choice changes CLAUDE.md's Identity section, which is
  policy. Policy changes are approved before merging, and the owner rules first.
  Round 12's round-end triage is the first point where the ruling and a build slot meet.

## C3. Strict status checks and last-push approval off on main: #4611 (Scorecard Branch-Protection 4)

- Moves: the `main` ruleset settings (strict up-to-date status checks, and dismissal on
  last push or approval of the last push). These are the owner's settings. No tracked
  file moves except the drift fixture `tools/policy/fixtures/required-contexts.js`, if
  R12-GOV-merge-integrity's ruleset drift check (#4612) lands first.
- Options:
  1. **(recommended)** Keep both off. Record the reason: strict checks make every pull
     request re-run its gate after each main merge, and the owner's CI rulings bound CI
     load. Close the finding as a recorded decision.
  2. Turn on last-push approval only. A push after an approval needs a new approval.
  3. Turn on both.
- Cost: option 1 is zero build cost. Option 2 adds one review per post-approval push; the
  count of such pushes is unmeasured and is read from the pull requests' timelines at
  `<BASE>`. Option 3 adds one gate run per open pull request per main merge; the cost is
  unmeasured and is read as open pull requests times main merges per day over the round.
- Null control: with option 2 on, a pull request approved at its head and merged with no
  later push merges unchanged. One pushed after its approval is held.
- Destination: **round 13**. The setting is the owner's (CLAUDE.md, "Identity"), and its
  CI cost needs the measurement above at `<BASE>` before a ruling. Round 12's round-end
  triage takes the measured card.
