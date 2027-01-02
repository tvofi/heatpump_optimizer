# `review_packet.py`

- `review_packet.py` — the fix reviewer's packet at the frozen head: three-dot
  diff (with `--reviewed-head <rh>`, which `bus.sh dispatch` and
  `cloud_dispatch.py --role reviewer` pass on, a later round's `git diff <rh> <head>`
  and the verdict naming `rh` instead; a first round, an `rh` not the head's
  ancestor or one no verdict names keeps the three-dot diff and says which), the head's check runs as read (red, pending, `none` or green, with run
  ids), `carry_audit.py` and `figure_lint.mjs` at the head, the finder's
  harness at both ends when one is named (`--harness`, at the base and
  untouched by the diff, or `--harness-file` outside the tree; `none named`
  and `not run` otherwise), the mutation-ledger diff, and whether the verdict owes
  the `Docs:` line (`fix-review.md` step 19), for which files, with the changed
  constants and labels as a start. When: through
  `bus.sh dispatch`, which runs it in the checkout it is dispatching for; a
  cloud reviewer, whose dispatcher's copy is a path on another machine,
  renders its own from its dispatch prompt. Its first refusal is head_ready's
  review stage (`classify --stage review`, the answer `bus.sh dispatch` mints
  on; R11-INSTR-head-readiness part C): `head-ready: pending ... waits on:` or
  `head-ready: not ready ...: <cause>, reds: <name>=<class>`, an unread
  classifier failing closed. Refusal (the
  `SIGNALS` tuple names the render's signals other than `head-ready`): carry-audit, `figure-lint`
  (`figure_lint.mjs` refused the body), `moved-head` (the pull request head is
  not the dispatched one), a `## Head` not naming the head, a
  `tests/structure.py` refusal at the head merged with main, an unanswered
  concluded red (a required one that `classify` reads WAIT or GREEN apart). A required context concluded failure also refuses when
  `merge_train.py classify --pr` reads it RED or cannot read it (APPROVAL-OWED
  prints the `approval-owed` advisory instead, P345; WAIT or GREEN prints
  `required-wait`/`required-green`, #3379: classify decides, as in `bus.sh`).
  So does a host path, or a hot file shared with an open pull request holding an
  unboarded merge verdict (with `HPO_BUS_TRAIN_STATE` unset the boarded fact
  is unread: an advisory, never a refusal). So does a `fix/<t>` head lacking its
  `handoff/<t>` tip (`handoff-not-applied`; on the round roster's topic, a
  head holding an older snapshot of that tip that its `## Head` names is an
  advisory). So does a body line citing a carry
  as landed that the roster ref lacks at the cited sha (`carry-landed`; a cited
  id that is no commit is that carry's own `unlanded: <id> is not a commit`
  line, a roster ref that is no object an unread advisory). So does an
  `instrument-self-tests` step red at the head that the diff's scope reaches
  and main's latest concluded job does not share (`introduced-red`, one line per INTRODUCED step or timeout, by
  `merge_train.introduced_at` through `ci_facts`: one filtered check-run read
  of the head per half of that job, and one job-step read of a red half). The scope is by
  `merge_train.selftest_unreached` over the three-dot diff, which counts every
  red when git cannot read it (R10-INTRODUCED-REDS-BARRIER, CI-4). A head job
  still running is an advisory of this signal, and so is an unreadable one until
  the third unread render in a row for that pull request, which refuses. The
  head-ready line above refuses separately, on a pending or not-ready answer or an
  unread classifier. A `head-note` refusal names the repair (`update_pr.sh`). The packet closes on the `carry_audit.py check` self-audit a reviewer runs before its verdict. `handoff`, run by
  `body_push.sh` before a PR body is pushed, refuses the structure and
  hot-file and `carry-landed` signals and `brief-carries` (a roster carry the body never names
  as `Carry N`). A refusal still
  WRITES the packet, so a held dispatch never withholds the evidence, except
  a host path, which writes nothing because the packet carries the diff.
  Unavailable (rc 3, `UNAVAILABLE`) is a different outcome: the seat cannot
  read the packet's inputs (no checkout, no `gh`/token, a missing tool, an
  unwritable `--out`), so it writes nothing and `dispatch` degrades.
