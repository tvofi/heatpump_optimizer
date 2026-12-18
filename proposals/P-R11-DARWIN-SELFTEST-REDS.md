# P-R11-DARWIN-SELFTEST-REDS (round-end instrument triage)
Twelve instrument self-tests red only on the local Darwin run since 2026-12-08T17:10Z (beat darwin-selftest lane):
beatd.py bus.sh cloud_dispatch.py cloud_relay.sh gh_calls.py heartbeat.sh hooks_setup.py offline_spy.py open_pr.sh owner_only.py round_metrics.py update_pr.sh.
Linux CI instrument-self-tests is the authority and does not carry them as owed reds; the board re-raises them every 3 h.
Proposal: the beat's darwin lane classifies a Linux-green, Darwin-red self-test as host-only once and stops re-raising it, or each script gets a Darwin skip naming its cause. Built at round-11 end per the instrument freeze.
prepr.sh joined 2026-12-13T05:45Z.

- Added 2026-12-16T11:37:12Z: `darwin-selftest: RED tools/audit/seat/pr_args.sh FAIL null control: open_pr with the code sha passes every check, and its failed push names its log` (macOS leg only; main push CI ed8258cbcf green). Missing from the list above until this re-verification.
- 2026-12-16 13:40Z: ciproxy seat's selftest replay copies steps away from their tracked path (st-tmp/bg/lib.sh missing): prepr/open-pr/pr-args/beatd/update-pr FAIL on #4298 (and update-pr on #4301 earlier). mkfire step 3b now says run from root at tracked path with RUNNER_TEMP set.
- 2026-12-16 14:52Z: haiku ciproxy seat (4298) ended its turn on a background until-loop at 14:19Z and idled; brief forbids it. Re-fired on sonnet with an explicit foreground-poll line. Candidate: move ciproxy to sonnet, or add the foreground line to mkfire.

## 2026-12-16 addendum: stress.py false reds in the ciproxy replay
ciproxy ran tests/stress.py beside the self-test replay on one box; it failed on CPU/latency ratios at #4296 (no log), #4298 (69.19x vs 68.54x) and #4295 (report 27.3 ms vs ref 23.8 ms). #4296's alone re-run passed 123/123 (63.48x). Overlay ciproxy-stress-alone: re-run stress alone when it fails. Permanent fix: the ciproxy brief (or a tracked ciproxy driver) serializes stress.py after every other check.

## 2026-12-16 addendum: review packet refuses a ciproxy-cleared head
bus.sh's review_gate overlay accepts a ciproxy PASS at the head, but review_packet.py render then refused #4295 with `REFUSE head-ready: pending at stage review ... waits on: gate`. Overlay bus-ciproxy-packet (r11/proto/bus-ciproxy/bus.sh, backup bus.sh.bak-pkt-20261216) treats that one refusal as "packet unavailable" when the same head was cleared by ciproxy. Permanent fix: review_packet's head-ready read takes the ciproxy result as a gate stand-in, under the owner's 12-16 remedy.
