#!/bin/bash
S=/Users/timmalmstrom/hpo-orch/r10s6
M=merge-seat-a0952c51; D=dispatch-seat-a76d12dc
T=$(date -u +%FT%TZ)
grep -E '^[[:space:]]+\[[^]]+\] ' $S/orch-scratch/undisp.txt | sed -E 's/^[[:space:]]+\[([^]]+)\] ([^ ]+).*/\1|\2/' | while IFS='|' read kind key; do
  case "$kind" in
    MERGE-READY) if [ "$key" = "#4110" ]; then a="HELD-FOR-STAMP record PR, merges at the stamp only; never forced -- orchestrator"; else a="in train batch 20261209-074555 (pid 94047), train-hold release/record beat being cleared -- $M"; fi;;
    postmerge-owed) a="re-run postmerge.py once main gate reads green; main red is ci-ratchet gh HTTP 502 job 148110102424, rerun --failed -- $M";;
    main-red) a="ci-ratchet job 148110102424 failed on gh HTTP 502 artifact fetch (transient, not a gate-file change); rerun --failed -- $M";;
    RECORD-OWED) a="#4110 e75d9e93 record PR held for the stamp; record beat / train-hold being resolved -- $M";;
    DIRTY) a="merge-tree check; conflict fixers on cloud for #4146 trig_014uCB8LYn3sfk6pDKJXwfj3, #4149 trig_01Ft4tFU9V96EktNYyAD4gt6; #4130/#4153 routed -- $M";;
    "RED unanswered"|red-unowned) a="dependabot red; rerun failed jobs after #4183 lands, reviewer payload once settled -- $M + $D";;
    REVIEW) a="REVIEW OWED #4139 15ec786c / #4141 6060e22b: reviewer payloads when CI settles -- $D";;
    "REVIEW STALLED") a="reviewer fired this session (#4148 trig_018cnHc3ziNhWqoWHUSDAQLi, #4154 trig_01AqsXRXrLhFFZY6XhBxzCPg, #4164 trig_0149mYMZYxLpkQ4fNRUWeuFs, #4173 trig_01CExfKE4ecaM1j5JskKgjky); verdict awaited -- cloud reviewer";;
    "RAISE APPROVAL") a="mandate 6893738184 budget-raise approval at head once the merge verdict lands (mandate_approve.sh) -- orchestrator";;
    code-owned) a="mandate review as tvofi at head once a merge verdict lands there -- orchestrator";;
    confirm-owed) a="bus.sh confirm 4159 1650071b by hand -- $D";;
    probe-refused) a="verdict re-push with survivors listed / Carry markers, or route the red (rev-4180) -- $D";;
    seat-no-return) a="heartbeat check; re-fire resuming from predecessor refs if silent >60m -- $D";;
    carry-fold) a="carry_fold.py, route carries to a live group -- $D";;
    DESIGN-BUILD) case $key in r11-owner-flow-meter-heat-p2) a="decided 08:35Z under mandate 6893738184: keep todays rule (does_not_follow latch kept); ruling commit on design-verdict + fixer re-fire from handoff-wip 6145d69b -- dispatch-seat-a76d12dc";; r11-outside-thermal-price) a="fixer on cloud trig_014Xnw6AeC5YtxZDfUi3gUQm; heartbeat check -- $D";; *) a="design approved 9795838c; fixer payload now -- $D";; esac;;
    OUTSIDE-CHAIN-IDLE) a="next ready stage dispatched as cloud payload (outside never slips) -- $D";;
    NEEDS-TITLE) a="title supplied per its instrument -- $D";;
    handoff-no-pr|handoff) a="opener payload, or dispose if superseded/non-PR artifact -- $D";;
    blocked-stop) a="stop reason read; re-route or dispose with evidence -- $D";;
    *) a="routed to $D for triage";;
  esac
  echo "$T OWED-ACK $kind $key ttl=1 $a"
done >> $S/seat-ledger.md
