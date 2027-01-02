# `bus.sh`

- `bus.sh` — git refs as the programme's message bus: seats publish verdicts
  on refs, the orchestrator watches. When: a reviewer seat with no other
  channel, or an orchestrator collecting several lanes' verdicts at once.
  `push-verdict` refuses a verdict, relayed or not, without the well-formed `Docs:`
  line of `fix-review.md` step 19 where `review_packet.py docs-line` reads that the
  change (for a delta review, its delta) alters the meaning of code under
  `custom_components/` or `tools/`; a nonce absent from `$HPO_BUS_STATE/docs-nonces`
  was minted before the rule and posts without it.
  `orphans` discharges a handoff by name only when that `fix/<t>` or
  `fix/<t>-pr` head carries the tip; a named head behind it is
  `repair=update`. A topic whose return is a seat or state ref
  (`topic_grammar.py`'s `owes_pr`) is skipped and counted, and a further attempt
  whose base's pull request merged at or after its tip prints `ATTEMPT`,
  uncounted as stranded.
  With `HPO_BUS_TRAIN_STATE` set, each merge verdict it posts is added to
  the merge train there (`merge_train.py add --auto`, one `BUS train-add`
  line; the output in `train-add.log`); a refused add never fails the post.
  `dispatch` is the worker registry's one writer (`$HPO_BUS_STATE/dispatched`,
  `<pr> <head> <reviewer> <nonce> <utc> <model|->`): it closes
  `reviewer-fire <pr> <head>` in the ledger (`$HPO_BUS_LEDGER`, else
  `ledger.py`'s default log), `--nonce` re-records a relay-minted nonce for the
  seat fired with it, and from a fourth round it needs the body's `## Re-cut`
  note or `--past-three <reason>` (logged in `past-three`). `dispatch`
  refuses (mints no nonce, records nothing) an open same-repo
  `handoff/selftest-absorb` -> `main` pull request authored by
  `hpo-author[bot]` (id `331381602`) at the dispatched head changing only
  `tools/ci/selftest_closures.json` in place, reusing `selftest_absorb.py`'s
  `automerge_refusals`; any API error or mismatch fails closed to full review
  (P850). `confirm` grades
  card C8 at the pull request's live head when `review_carry.py` answers CARRY
  from the verdict's head to it (a main merge, a bot commit inside its paths),
  so a red that commit cured no longer refuses and a head still red does;
  FRESH-REVIEW, an undecidable range or an unreadable head grade the verdict's
  head. A carried post prints `BUS carried <pr> <verdict> -> <head>` and appends
  `<pr> <verdict> <head> <utc>` to `$HPO_BUS_STATE/carried`, which
  `orchestrator_tick.py` prints as `CARRIED:`. `confirm` writes
  the record's model as `bus-model:` on `verdict/<pr>`, which
  `review_strength.py --guardrail` reads as a model arm; it refuses a replay of
  a posted tree before it pushes. `dispatch` first renders the review packet
  (`review_packet.py`) and names it as `review-packet:`. A REFUSED packet (the
  head is unfit: rc 1, a named signal) refuses the dispatch and records
  nothing; a packet this seat cannot RENDER (rc 3, `UNAVAILABLE`: no checkout,
  no `gh`, no token, an unwritable path) dispatches anyway, names no packet,
  and says why in `review-packet: unavailable -- <reason>`. A head is
  dispatched only when head_ready's review column, asked through
  `merge_train.py classify --stage review`, reads it ready (`review_gate`, the
  one guard before every mint, `dispatch-handoff` with a pull request included,
  asked there at the pull request's live head): not ready prints `REPAIR-OWED
  ... (cause: <cause>): <reds>` (a repair owed to the fixer, rc 5, never a
  `REFUSE:` a retry loop re-tries), a moved head refuses, and pending prints
  `bus: PENDING <head> waits on: <names>` and exits 3; none of them mints or
  records. An unreadable answer refuses and records nothing; APPROVAL-OWED (rc 4:
  the red is only a budget raise's approval, which follows the review) dispatches
  and prints its line (`$HPO_CLASSIFY`, read in merge_train.py, replaces the command for every caller in self-tests).
  Pending and not-ready heads are also read by `dev/audit/rca/inherited_red.py`
  (R11-CIRED-INHERITED, against the main the head's run merged, which the
  classifier's red-at-main's-tip class does not read; `$HPO_BUS_INHERITED` in
  self-tests): pending on `INHERITED ... tip=green` prints `REPAIR-OWED` naming a
  merge of `origin/main` (`remerge_main.sh`, never a re-run) and exits 5; on
  `tip=red` or an unread answer it stays pending and the line says so; a
  not-ready head's `REPAIR-OWED` line names the inheritance; a moved head refuses
  before the read.
  `confirm` reads its post back through `merge_train.py posted-verdict`
  (`$HPO_BUS_POSTED` in self-tests): a signed verdict whose post was refused, or
  a merge verdict the read-back does not find, prints `BUS signed-not-posted <pr>
  <commit> <cause>`, never `BUS posted`. The merge verdict's head is graded by
  `classify --stage verdict`. With `--reviewed-head <rh>`, a range
  `review_carry.py` answers CARRY refuses only when the latest verdict naming
  `rh` on `verdict/<pr>` is merge; a blocked one, or none, dispatches and prints
  `review-carry: <rh> was blocked|has no verdict, so a fresh review is owed`,
  and an unreadable `verdict/<pr>` refuses (P348). The renderer is handed `--reviewed-head`
  too, so the packet is that round's delta.

The design steps (decision 0014) write the same append-only way:
`bus.sh push-design <topic> <design.md>` adds `design.md` to `design/<topic>`;
`bus.sh push-design-verdict <topic> <verdict.md>` adds `verdict.md` to
`design-verdict/<topic>`. The topic is the roster group id. The verdict's first
line is `Design review: approve <sha>` or `Design review: revise <sha> <class>`,
and `<sha>` must be the current tip of `design/<topic>`: a design that moved
under the review is refused, and so is a topic with no design ref.
  `push-verdict` refuses, before `review/<pr>` moves, a verdict with a line
  its post would refuse (`ref_privacy.py body-lines`, naming the line) and
  one whose finding items name no valid `Carry:` (`carry_audit.py check` at
  origin/main and the round's roster branch, as the train's pre-flight reads
  them); its push carries a 500 MB `http.postBuffer` (#2563's HTTP 400).
  `dispatch` no longer reads delivery rows or special-cases `dependabot[bot]`
  (card C5).
  `watch` holds `<state>/watch.lock` (a directory naming its pid): a second
  watcher refuses naming the holder; a dead pid's lock is taken over.
  `dispatch-handoff <topic> <tip> <reviewer>` (R10-DISPATCH-AT-HANDOFF Carry 0) starts a
  reviewer before the pull request exists: it records `topic:<topic> <tip> ...` in the
  registry (`cloud_relay.sh` `topic_verdict` and `bus.sh` `rekey`/`handoffdup` read it), refuses a tip that is not `handoff/<topic>`'s or a second
  reviewer at one tip, and reads no row, packet or CI. `rekey <topic> <pr>`, run by
  `open_pr.sh`, appends the record under the PR (rc 3: no handoff dispatch; idempotent).
  `adopt <pr> <comment id>` (decision 0017) adopts an allowlisted outside
  contributor's merge verdict: it fetches main, checks it out to a throwaway
  worktree and runs that copy (`adopt-from-main`, which refuses from any other
  tree), so `outside.py check`, `policy_lint.mjs --pr-body`, `carry_audit.py`
  and every `push-verdict` gate are main's. The comment's first line names the
  live head and equals the first line of VERDICT.md in the fork commit its
  `review-commit: <sha40>` line names; that commit is read with `ls-tree` and
  `cat-file` only (regular files, VERDICT.md and `ev/`). It records the
  dispatch as reviewer `outside:<login>` and proposes on `review/<pr>`;
  `confirm` is unchanged. Refusal: every reason above, moving nothing.
