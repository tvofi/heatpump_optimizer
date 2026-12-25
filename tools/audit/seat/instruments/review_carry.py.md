# `review_carry.py`

- `review_carry.py` — answers, from two shas and their commit range,
  whether a moved head still needs its own review: `review_carry.py
  <reviewed> <new>` prints the branch-only commit count, their subjects and
  exactly one `CARRY`/`FRESH-REVIEW` (`git rev-list --count <reviewed>..<new>
  --not origin/main` counts and lists the range; CARRY is
  `tools/pr/app_approve.sh --carry` carrying it — each merge git's automatic
  one, claim files a pure union or main's driver output, each bot or
  delivery-row commit inside its subject's paths, each commit of the branch's
  own leaving the head the reviewed one merged onto main, each of main's
  driver files at the head an automatic writer's (#3077), the branch's own
  diff equal (Lever L6: the PR's patch is the one reviewed) — asked, never
  copied, so the two cannot answer one range oppositely; a merge of the
  branch's own previous head, update_pr.sh's re-cut, and a revert with its
  re-apply pass, and a hand-resolved conflict does not). When: before
  dispatching a reviewer at a moved head, and in a verdict that re-issues a
  prior one — the owner's 2026-10-27 ruling, "if there are no code changes,
  the previous review can be carried", made mechanical. Refusal: an unknown
  sha, a missing main ref or a missing commit cannot be decided (exit 2, no
  verdict line, so it is never read as CARRY); a force-push is
  `FRESH-REVIEW`, and so is a range `app_approve.sh --carry` refuses, with
  its reason: a commit changing a line, a bot subject outside its paths.
  `--verdict-only` prints the token alone. `bus.sh confirm` grades card C8
  at a live head it answers CARRY for. `bus.sh dispatch` without
  `--nonce` also calls it, on `--reviewed-head` or else the head of the latest
  merge verdict, refusing on CARRY only when the latest verdict naming the reviewed
  head on `verdict/<pr>` is merge (a range never says what a review decided:
  P348). `cloud_relay.sh` runs it with `--verdict-only` too, in its pending-ci
  and handoff verdict arms. `--self-test` grades the ranges.
