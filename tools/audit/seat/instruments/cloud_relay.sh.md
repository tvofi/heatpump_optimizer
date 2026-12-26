# `cloud_relay.sh`

- `cloud_relay.sh` — the orchestrator's half of a cloud reviewer's return:
  `cloud_relay.sh <pr> <nonce> <head40>` fetches
  `probe/rev-<pr>-<nonce8>`, grades it, then runs `bus.sh push-verdict` locally,
  where the dispatch record lives; `bus.sh confirm` follows as for any verdict.
  When: a `probe/rev-*` ref appears after dispatching a cloud reviewer. Refusal:
  a nonce that does not match the verdict's `bus-nonce:` line, a ref whose
  commit subject (`verdict <pr> <head>`) or verdict first line names another PR
  or head, a missing `ev/`, and a ref already relayed. The ledger of
  `<ref> <sha>` under the state directory is written after `push-verdict`
  succeeded, or by the delivered guard when `review/<pr>` already carries this
  verdict's tree. It is also written after a push refused non-fast-forward whose
  fresh tip already carries that tree. A re-pushed ref relays again. `--self-test` grades each
  refusal against a clean ref, with `push-verdict` stubbed. It is
  not offline: some rows call `gh pr list` and `gh pr view`. It also
  NORMALISES one shape and logs it (`normalised first line: A -> B`): a blocked
  first line whose tail the reviewer wrapped, `blocked <head> [class: reason]`,
  loses its one outer bracket pair in the relay's temp copy, which is lossless
  and puts the line in `bus.sh`'s grammar (`blocked <head> <class>: <reason>`).
  Chosen over refusing because the relay is the one place the verdict can be
  repaired without a round trip to a cloud seat that has exited, and the
  rewrite changes no word; a bracketed merge suffix, a nested bracket or a
  class outside `[a-z-]+` is refused unchanged (stripping a merge suffix would
  lose text). `cloud_dispatch.py`'s prompt now gives the unbracketed grammar.
  `cloud_relay.sh --watch [--interval N] [--once]` is the orchestrator's poll
  loop, tracked: every N seconds (default 120) it runs the probe arm, which
  lists every `refs/heads/probe/*` with `git ls-remote origin`. A probe ref
  that is not `rev-*` (a probe seat's return, a stray push) is
  `OWED <utc> probe-ref <ref> <sha>` in `<log>.level` until
  `cloud_relay.sh dispose <ref> <sha>` records it handled: a level, not a
  diff, so a missed line is repeated rather than lost, and a disposed ref
  that moves is owed again at its new sha. Every pass REWRITES its kind's
  lines in `<log>.level` and appends none to the log (appended, 2026-10-21: 34757 copies
  of ~281 items once reached the board); `dispose [--log FILE]` drops the
  line at once from the level beside that log (the pass's `--log`), and a
  failed listing leaves the level as it was. It relays each `rev-*` ref+sha
  once, taking the head and full nonce from the dispatch record (`$HPO_BUS_STATE`
  or `~/.zcode/bus`, `pr head thread nonce`). A ref with no record is logged and
  left for a later pass; a refused ref+sha (relay rc 2, a refusal of the ref
  itself) goes to `<ledger>.refused` and is not retried until it is pushed
  again, so one refusal does not repeat every interval. Any other failure (a
  push or a fetch; an HTTP 400 push once left a verdict refused in silence for
  3 h) is retried on later passes, `HPO_RELAY_TRIES` times in all (default 3),
  then refused. A refusal prints `REFUSED <ref> <sha> <reason>` (the relay's
  last stderr line) and is `OWED <utc> probe-refused <ref> <sha> <reason>` in
  `<log>.level` until disposed; one refused before reasons were kept stays
  silent. Run it detached (`daemonize.py`); it uses ls-remote, not the REST
  quota. `--once` is one pass.
  `--confirm` (on `--watch` and on a single relay) keeps going past
  `push-verdict`: after one that passed it runs `bus.sh confirm <pr>
  <review-sha>` (review/<pr>'s tip as `git ls-remote` answers it, when that tip
  carries this verdict's tree: confirm takes only a tip) and appends `POSTED
  <utc> <pr> <sha>` to `--log FILE` (default `cloud-relay.log` under the state
  directory), the file the orchestrator reads. An unconfirmed verdict is not
  logged: stderr gets `UNPOSTED #<pr>: <why> (the verdict stays owed in the
  ledger)`, `<why>` carrying confirm's last output line when confirm failed.
  Two verdicts once sat relayed and unposted for 20 minutes. Confirm
  never runs after a refused relay or a failed `push-verdict` (the
  non-fast-forward case above, whose tip carries the verdict, is no failure), and those write
  no line (the refusal is printed; `--watch` also keeps it in `.refused`).
  A `push-verdict` refused non-fast-forward (review/<pr> moved under it) is
  run again, three times at most: `bus.sh` re-reads the fresh tip and appends
  the same verdict there, never forcing; a fresh tip already carrying this
  verdict's tree is not re-applied. Both are printed, and so is
  `review/<pr> remote tip <sha>` after the push.
  `cloud_relay.sh pass [--confirm] [--log FILE] [--loop [--interval N]]` is the
  orchestrator's whole beat as ONE entry point (it replaces the session-local
  `relay_watch.sh`): a driver calls it once per tick, or `--loop` repeats it
  (default every 120 s). A pass first judges its own checkout by `toolchain.py behind --bound 0`:
  behind `origin/toolchain/stable` on the seat paths, or that ref absent, it prints one
  `cloud_relay: RELAY-STALE <why>` line and runs no arm (a `--loop` goes on; carry 0 of
  R11-TOOLCHAIN-FRESHNESS). Fresh, it takes the one open-PR listing, then runs the relay arm above,
  then with `--confirm` the confirm arm, then the handoff arm (which launches
  its updates as jobs and never waits on one, so a pass ends in seconds and a
  verdict returning during an update posts on the next pass), then the stuck arm. Stuck arm (a
  report-only trial, triage P163): each branch lock held now whose recorded
  start epoch is older than `HPO_PUSH_STUCK_SECS` (default 900) prints
  `STUCK <branch> <pid> <age>s` (the lock's name, the run's pid) and is
  `OWED <utc> push-stuck <branch> <pid> STUCK ...` in `<log>.level`; a
  released lock is never read. A lock whose name is exactly one a live relay
  job recorded has `HPO_RELAY_JOB_STUCK_SECS` (default 7200) instead, and its
  why ends ` relay-job`; a hand run's lock sharing its prefix keeps 900 s. Confirm arm: the ledger is written
  before confirm runs, so a confirm that failed, or a relay by a stale script
  or a call without `--confirm`, was never confirmed later (#2659, #2632). For
  every `review/<pr>` tip the relay pushed (its `bus-nonce:` matches a
  ledgered `probe/rev-<pr>-<nonce8>`) whose tree is not in `bus.sh`'s posted
  record (`posted-signed`), it runs `bus.sh confirm <pr> <tip>`: `POSTED` on
  success; on failure `OWED <utc> confirm-owed refs/heads/review/<pr> <tip>
  tries=<n>/<max>: <last output line>` in `<log>.level`, retried next pass up
  to `HPO_RELAY_CONFIRM_TRIES` (default 3), then owed untried until the posted
  record shows it or `dispose` takes it (`dispose` takes `review/` refs). A tip
  with no dispatch for its PR, head and nonce is owed `undispatched` and never
  confirmed; a tip the relay did not push waits for the orchestrator's own
  read. Its only `gh` call is `gh pr list`, made when the pass left no open-PR
  listing; `bus.sh confirm` posts.
  Handoff arm: for each OPEN pull request, topic = the first of
  `topic_grammar.py handoff-topics <headRefName>` with a `handoff/` ref
  (`fix/<t>-pr` is `<t>-pr`, then `<t>`: review_packet.py's read, so #3358's
  `handoff/r10-combi-tank-pr` is not left behind an older `handoff/r10-combi-tank`);
  if `handoff-body/<topic>` and `handoff/<topic>` exist and the handoff is
  not an ancestor of the PR head, it launches `update_pr.sh <branch> <code-sha>
  <BODY.md> <issues>` as a detached job (issues = the body's closing keywords;
  the job is a `relay-jobs/job.*` directory under the state dir holding BODY.md,
  its fields, start, wrapper pid, output and, at its end, its status, removed
  at the reap, since prepr refuses a body directly in a shared temp root). The
  wrapper runs outside the relay's process tree in a group of its own, and the
  update in another (pr_own_group): a stopped relay, or a signal to its group,
  leaves the job, and the update ends its own tree. Each handoff arm first reaps
  every ended job, printing `REAPED #<pr> rc=<n> after <s> s` (the enumerator
  of the job bound: `grep -o 'REAPED #[0-9]* rc=[0-9]* after [0-9]* s' <log>`),
  and runs its tail: a BUSY 75 is skipped, a refusal recorded as below, and on
  success of a code update `approve_held_runs.sh` on the branch, then `bus.sh
  dispatch <pr> <new head> cloud`. It then opens `reviewer-fire` for `<pr>` at
  `<head40>`, with `nonce=<nonce>`, in the ledger, or `dispatch` when the
  new head could not be read or the dispatch failed. A failed approve opens `approve-held-runs`, and a body-only
  update does none of this (firing the cloud reviewer stays with the
  orchestrator). A wrapper gone
  with no status is reaped rc 1, retry class, `update ended without status`; a
  partial status keeps the job. Then it launches up to `HPO_RELAY_UPDATE_SLOTS`
  (default 1) live jobs: a PR with an unreaped job is `handoff-skipped ...
  #<pr> UPDATING pid=<p> <age>s`, one past the bound `#<pr> QUEUED: <n> of <m>
  update slot(s) running`, and a key reaped this pass waits for the next. It only updates an
  existing PR, which the soft cap never refuses (it gates only group dispatch).
  Hold: `cloud-handoff-hold` under the state dir lists PR numbers, one per line
  (blank and `#` lines allowed); only the orchestrator writes it. A listed PR
  whose handoff is ahead is not updated and prints `HELD #<pr> <handoff tip>`
  once per pass, so a frozen PR's head stays put while its handoff branch keeps
  moving; removing the number resumes it. A missing or empty file holds nothing;
  a line that is not a plain PR number refuses the whole handoff arm for that
  pass (rc 2, `OWED handoff-hold-malformed` in `<log>.level`), never hold-all or hold-none.
  `cloud_relay.sh held <pr>` answers from the same file (rc 0 held, 1 not, 2
  malformed) for a driver that updates PRs itself.
  Tools tree (P283): the update runs `update_pr.sh` from `<state>/relay-tools-<k>`, one per update slot,
  a worktree the relay adds once detached and checks out at origin/toolchain/stable
  (the promoted ref `pr_tools_fresh` reads) before each update when clean, so it passes
  however stale the relay's own checkout is (never moved: bash reads a running script as it goes). A
  dirty tree is refused by name, left untouched and owed as `handoff-update`;
  one held by a live relay or job (`relay-tools-<k>.lock`, the job's wrapper pid
  once launched, freed at the job's end; a dead pid's taken over) is
  busy, owed `handoff-skipped` for the pass, and retried next pass.
  No skip of a handoff the head lacks is silent (#3358): a hold-file skip is
  `handoff-held ... #<pr> HOLD`; no body ref is
  `HELD-NOBODY` (`handoff-held ... #<pr> NOBODY`); an unreadable ref or head,
  a busy tools tree, a BUSY update or an unreadable body is
  `OWED <utc> handoff-skipped <ref> <tip> #<pr> <why>` in `<log>.level`, rewritten
  every pass. A head holding its handoff is owed nothing.
  Freeze (R10-FLOW-ROSTER-FREEZE): a PR whose live head is under review is not
  updated either, so roster edits accumulate on the handoff ref and land between
  reviews: a `Fix review: merge <head>` tip on `verdict/<pr>` at that head
  (`HELD-VERDICT`), or a review of that head in flight with no verdict at it
  (`HELD-REVIEW`: a `bus.sh dispatch` record of the PR at the head, the worker
  registry and only it, P288; its nonce prefix and time are printed as
  `dispatch=<nonce8> at=<utc>`). A verdict ref the listing names but the fetch
  cannot read freezes too (`HELD-UNREAD`): it may be a merge at the head. A
  blocked verdict, or one at an older head, freezes nothing. A review whose
  verdict came back (`probe/rev-<pr>-<nonce8>`) and that the relay refused
  (`cloud-relayed.refused`) or `dispose` took is over: `RELEASED-REVIEW`, and
  the update runs. Else the HELD-REVIEW line names the probe's state:
  `probe=none (in flight)`, `probe=<sha8> relayed, not yet on verdict/<pr>`, or
  `probe=<sha8> held by the relay (dispose it to release)`. Each prints
  `HELD-<why> #<pr> <handoff tip>[ dispatch=<nonce8> at=<utc>]` once per pass and is
  `OWED <utc> handoff-held <ref> <tip> #<pr> <why>` in `<log>.level`;
  `cloud-handoff-release` (the hold file's grammar) releases a listed PR from the
  freeze, never from the hold, for new work that voids a merge verdict.
  With no body ref, a handoff already inside its PR does nothing; one ahead of
  the head prints `HELD-NOBODY` and is owed `handoff-held ... NOBODY`.
  A body names the code head it was
  pushed for in its commit's `Code: <sha>` trailer (`body_push.sh`, V147): one
  naming another head than the handoff tip runs no update, is owed as
  `OWED <utc> handoff-body-stale <ref> <tip> body names <sha12>`, records no
  failure and is retried next pass; a body with no `Code:` line updates as
  before. A handoff already inside its PR is body-only (R10-FLOW-BODY-ONLY):
  its body, when this relay has not yet applied it and its `Code:` names the
  tip, goes to `HPO_UPDATE_BODY_ONLY=1 update_pr.sh <branch> - <body>`, which
  PATCHes the body and pushes nothing, once per body move; an update that
  would move the head refuses, pushes nothing and is owed `handoff-update`. `cloud-handoff-bodied` holds
  `<topic> <body-sha>` for every body applied, by an update or body-only; a pass
  that finds no such file records every contained topic's body and runs
  nothing (the seed), and a contained body with no `Code:` line is recorded
  and left alone. A handoff ahead of a body that does not name its first 8
  characters is partial work: `cloud_relay: HELD-BODY #<pr> <tip8>`, owed as
  `handoff-held ... BODY`, retried next pass. Levels `handoff-no-pr` and
  `handoff-hold-stale` (a hold-file line whose PR is not open) are published
  before the serial per-PR loop. Level `handoff-body-unapplied`
  (`cloud_relay: BODY-ONLY` line: a body-only handoff left unapplied, by the
  hold file or for want of a `Code:` line, while its body tip is newer than the PR head's commit) is published after it.
  A failed update is noted in `cloud-handoff-failed` by
  `<topic> <code-sha> <body-sha>` (so a new body re-triggers it), its reason, the update's last `REFUSE` line else
  its last line, kept beside it in `cloud-handoff-failed.why` (tab-separated),
  owed as `OWED <utc> handoff-update <ref> <sha> <why>` (the `<why>` is the line kept in `cloud-handoff-failed.why`) in `<log>.level` while
  that entry matches, and retried only when the handoff (or body) moves, except a
  refusal that is not of a body-content step (`ancestry reds`, `ci predict`): it reruns after
  `HPO_RELAY_RETRY_BACKOFF` (1800 s), three runs at most (`cloud-handoff-failed.tries`), and is then
  recorded and owed as above. A refusal of `unpinned sites`, `carry`, `figures` or the body contract is recorded at once. The
  update's output is held in a file until it ends, then replayed to the
  relay's stderr. An update that
  exits 75 is BUSY (another `open_pr.sh` or `update_pr.sh` run holds the branch's
  `upd-<branch>.lock`, typically the orchestrator's own update of that PR, or an `open_pr.sh` between its two pushes): it is
  not recorded, is owed `handoff-skipped ... BUSY: update_pr: <last line>` for
  that pass, and the next pass retries it. An update that exits 76 (`update_pr: CONFLICT main=<sha> ...`) is a
  fixer's reconcile, not a retry: kept with main's sha in `cloud-handoff-failed.conflict`, spending no try, owed
  `handoff-update ... CONFLICT main=<sha12>: fixer reconcile, merging <what>: <paths>`, and not run again until
  its handoff tip, its body or origin/main moves. `dispose refs/heads/handoff/<topic> <sha>` records that tip's
  refused keys in `cloud-handoff-failed.disposed`, so a disposed refusal is neither rerun nor owed again; a later
  refusal, or a new body, is. A handoff-time verdict held stale is refused as `stale-verdict <merge|blocked|unread>
  ...`, its kind read from the verdict's first line; a blocked one is also `fixer-round <ref> <sha> blocked ...` on
  the level, the fixer's queue, until disposed. The update is a
  detached job outside the relay's process tree. Neither the relay's exit reap
  nor a signal to its group reaches it, and the first `jobs_reap` after it ends
  reads its result. The
  `handoff-no-pr` lines in `<log>.level` are `ledger.py level`'s fold of
  every `handoff/*` and `handoff-body/*` ref, rewritten every pass. A ref is
  owed unless it is a state ref (`audit-r<N>-plan` or `-roster`), its topic has
  an open pull request, it is disposed at its sha, or its pull request merged
  at or after the tip's commit time. Nor is it owed when its code tip is already
  carried (`ledger.py landed`, the one classifier `bus.sh orphans` asks too): by
  main or a live `fix/*` head (ancestry, clean merges), or by main's content
  (reverse-apply, an empty net change, content). There is one line per topic
  (a body ref rides its code ref's), each with its tip's commit time and, if
  there was one at that tip, the last opener attempt. A failed PR listing or ledger read leaves those lines as they
  were, since an empty list would make every ref look orphaned.
  Every event the relay owes (`verdict-unposted` at
  each passed push-verdict, `reviewer-fire`, `approve-held-runs`, `dispatch`)
  is opened in the ledger, never appended to the log, which keeps only the
  `POSTED` journal.
  Relay guards (R10-RELAY-REPLAY): each pass prints `cloud_relay: state dir
  <dir>, ledger <path>, log <path>` once, so a loop restarted without
  `HPO_STATE_DIR` shows the wrong ledger. `relay` pushes nothing when
  `review/<pr>` already has a commit with the probe's tree (the delivered
  guard): the probe is recorded as relayed. A probe whose `ev/` holds names
  differing only in case (`ev/HEAD.txt` and `ev/head.txt`; a file `ev/a` and a
  directory `ev/A/x` too) is refused rc 2, naming both, and nothing is pushed.
  No-return line (triage P-E): each pass, a `dispatch/fixer-<topic>` tip older
  than `HPO_RELAY_NORETURN_SECS` (default 7200) and younger than
  `HPO_RELAY_NORETURN_WINDOW_SECS` (default 172800), with no `handoff-wip/`,
  `handoff/`, `handoff-body/<topic>`, `fix/<topic>-pr` or `fix/<topic>`
  commit newer than it, prints `SEAT ENDED NO RETURN <topic>` and is
  `OWED <utc> seat-no-return <ref> <sha> SEAT ENDED NO RETURN <topic> <age>h`
  in `<log>.level`. Git only; deleting the dispatch ref disposes it.
  No body (R11-CARRY-RELAY-P12 carry 0; `dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md`):
  inside the window, a fixer dispatch whose `handoff/` or `handoff-wip/<topic>`
  moved after it while `handoff-body/<topic>` did not, and whose newest code
  commit is older than `HPO_RELAY_NOBODY_SECS` (default 3600), is `OWED <utc>
  seat-no-return <ref> <sha> NO BODY <topic> code <tip12> <age>min continuation`,
  or `... pending fold` when the stop names `body_push: REFUSED CARRY-LANDED`
  alone by the carry-fold arm's reading (below); it reads its own listing of the
  four refs (the kept body's included) by name.
- Carry-fold arm (R11-CARRY-FOLD-REFUSAL): a stop is a BLOCKED.md at
  `handoff-wip/<topic>`; its refusal kinds are read from `REFUSAL`, the record
  `body_push.sh` keeps beside the refused body on `handoff-wip/<topic>-body`,
  never from the seat's BLOCKED.md prose. CARRY-LANDED alone is folded
  (`carry_fold.py`, then `body_push.sh` from `handoff/<topic>`'s tip); a kept
  body with no `REFUSAL` is one `predates REFUSAL: fold by hand` level line,
  never parsed; with no kept body the BLOCKED.md is read for the level line only,
  a refusal line indented or not. `cloud_relay.sh stop-kinds <wip> <kept|''>`
  prints a stop's kinds (rc 1: no BLOCKED.md; rc 2: no `REFUSAL`).
  Confirm arm (P332): a relayed `review/<pr>` whose PR is not in the pass's
  open-PR listing prints `confirm skip #<pr>: not open` once and is settled,
  owed nothing; a failed listing skips nothing.
  Handoff verdict arm (R10-DISPATCH-AT-HANDOFF Carry 0): `probe/revt-<topic>-<n8>` is a verdict
  returned before the PR opened. With no `bus.sh rekey` yet it prints `HELD-NOPR` and is owed on
  the level as `handoff-verdict-held` (never posted); once re-keyed it is relayed only when
  `review_carry.py <handoff head> <PR head>` answers CARRY, else `HELD-STALE` names
  `bus.sh dispatch <pr> <head>` and the ref is refused until disposed. `HPO_RELAY_PRHEAD` and
  `HPO_RELAY_CARRY` replace the head read and the carry command (self-test stubs).
  Pending-CI drafts (R10-CLOUD-POOL carry 5, moved to R10-DISPATCH-AT-HANDOFF): a verdict with a
  `pending-ci: <why>` line (a reviewer whose review is done while CI at the head is pending) posts
  only when `merge_train.py classify` reads the head GREEN; WAIT holds it (rc 75, one
  `HELD-PENDING-CI` line, retried next pass). RED holds it too (`HELD-PENDING-CI-RED`, rc 75).
  It is refused only after `HPO_RELAY_PENDING_RED_SECS` (default 21600) since the first RED read
  at that head, with no pass reading WAIT or GREEN in between. When a PR head moved since the
  draft and `review_carry.py` answers CARRY, the live head is classified instead,
  by the same rules. When it moved and the answer is not CARRY, the draft is refused,
  naming both heads, with `OWED re-dispatch`. `HPO_CLASSIFY`, read in merge_train.py, replaces the command
  (for every caller). A fired session
  with no return ref after the bounded window is `SEAT ENDED NO RETURN` (the no-return arm above).
- Owed red text (OWED-RED-TEXT-TO-CLOUD): a cloud seat has no `gh`. When the
  carry-fold arm reads a stop naming
  `body_push: REFUSED PREDICTOR` whose `PREDICT <check> ...` lines name a check
  in `merge_train.py owed-reds` (an unreadable set: every failing check), it reads
  that check at the topic's open PR head (`failure_logs.sh`: name, conclusion,
  error lines) into `<state>/cloud-owed-red-<topic>.md` and names that file on the
  `carry-fold` level line, for the orchestrator's next message to the seat. A
  refusal naming no owed red, or a topic with no open PR, adds no text.
  `HPO_RELAY_OWED` and `HPO_RELAY_FAILLOGS` replace the two readers.
