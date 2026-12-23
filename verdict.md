Fix review: blocked bab690e1ca7cd51a6f47c05df3d91f0d03223bb5 regression: a bus ref whose earlier round holds a finding takes no further verdict, clean or not
pending-ci: gate

Round 2, delta (553bac30..bab690e1), of PR #4899 (R12-OWNER-HOME-PATH). Body judged at e9f9165ecf5d23a6139da2918d25ed186f81ecd3; it names this head. All four items of round 1 are resolved. The repair of item 1 brings one new fault, and round 1's own repair text asked for exactly those arguments, so the fault is as much the reviewer's as the fixer's. The harness is round 1's, adapted; every probe is the reviewer's, on local bare repositories, with made-up paths.

## Blocking

1. **A clean verdict is refused for what its ref already publishes.** `append_commit` (tools/audit/seat/bus.sh:550) now passes `--commits "$c" --strict` without `--over`, so the base is origin/main and every earlier round on that ref is judged again. The earlier rounds are on origin already, bus refs are append-only, and nothing in the refusal can be fixed in the new verdict. Measured with the head's own `append_commit` (ev/bus_wedge.head.out): round 2 clean over a round 1 that holds a scratch root, or an address, is refused; over a clean round 1 it is sent. At 553bac30 all three are sent (ev/bus_wedge.base.out).
   It is live: of the 113 `review/*` and `verdict/*` refs on origin, 10 are refused for what they already hold (ev/live_bus.out). Three of their pull requests are open: #4830, #4851 and #4857; #4851's head has moved past its last verdict. The body's "refuse none of 43 pushes already made" read 10 review refs and did not meet this. Those counts are from a Linux container; the owner's host has more identities to match, so it can only find more.
   Repair: pass `${tip:+--over "$tip"}` too, as `cloud_dispatch.py` already does with its tip. Measured: the clean round is then sent, a round that adds an address is still refused, and the bus self-test stays at 273 checks, 0 failed. Add the wedge as a self-test arm. The old leaks stay origin_scan.py's to report.
   Carry: R12-OWNER-HOME-PATH

## The four items of round 1

- 1, bus and the other pushers: resolved. The planted evidence line is refused with no hook, with the hook, and from an old checkout (ev/bus_arm.head.out; two of the three were SENT at the base). `ci_probe.py`, both pushes of `cloud_dispatch.py`, and `stamp.py` read content. The body names the enumeration rule; run here, 10 of the 13 guarded files read content, and the three in `UNREAD` were read and their reasons hold.
- 2, origin_scan.py: resolved. The amended ref and the ref moved back are both still named (probe S1, S2; both were cleared at the base).
- 3, stale tracking ref: resolved. Refused at this head, sent at the base; both null controls, a live tip and a commit under one, are sent.
- 4, listed words: resolved by removing the option. No reference to it is left, and main never had it.

## The fixer's claims and the orchestrator's questions

- "probe.py's last arm does not test its claim": true. An earlier arm left the leak on the remote as h4. It is rebuilt here, with a line that prints whether the leak is still published first.
- "A NUL byte or a CRLF line can give a false refusal": true, and both fail closed (probe C and M). A NUL line with nothing to find passes.
- "bus.sh --self-test did not finish on macOS": not testable here. On Linux it finishes: 273 checks, 0 failed, and both new evidence checks ran and passed. Dropping `--commits` turns exactly those two red (ev/mutants_slow.out).
- session-start.sh --self-test installs the hook into the clone it runs from: confirmed, does not block. An ordinary session start leaves the same hook in the same clone (ev/hook_arm.out), the merge driver arm beside it has the same effect, and a hook of somebody else's is not replaced.
- The hook passes a push unjudged from a checkout without content_guard.py: confirmed, does not block. It says so, a refusal would stop every branch cut before this PR, and origin_scan.py reads what arrives. The instrument page does not list it; see the notes.

## Notes

- Note: mutation: one of the reviewer's mutants survives. In `tracked()`, not letting main's older tip vouch passes the self-test. Without that clause a clone one commit behind main would have all of main's history judged. It needs an arm.
   Carry: R12-OWNER-HOME-PATH
- Note: false-stand: origin_scan.py keeps a line for a rebuilt branch when its new commit was already judged clean under another name (probe R1: named; a fresh scan is clean). A handoff ref and its pull request branch share commits, so it can happen; `accept` silences it. The code is the same at 553bac30.
   Carry: R12-OWNER-HOME-PATH
- Note: undocumented-gap: "What it cannot stop" in instruments/content_guard.py.md names `--no-verify`, the API and a fork, not a checkout without the guard.
   Carry: R12-OWNER-HOME-PATH
- Note: false-refusal: the NUL and CRLF refusals above are left as they were.
   Carry: dismissed: fails closed, and the push can be repaired by its author

## Confirmed

- Self-tests at this head, Linux: ev/selftests.out, no FAIL line. session-start.sh: 27 passed, 0 failed. `ref_privacy.py --check`: 0 refused.
- Mutants: every other mutant is killed (ev/mutants.out, ev/mutants_slow.out).
- The delta touches no version, notes, claim, golden, budget or closure file. The head merges cleanly into origin/main.

## Not done

- The gate and the mutation table were not run (CI's). The macOS lane was not run. The pull request's branch is still at 553bac30.

RESULT blocked: 1 blocking item, 4 notes; round 1's 4 items resolved
