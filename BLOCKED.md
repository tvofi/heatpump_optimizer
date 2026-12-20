BLOCKED: body_push.sh r11-class-ratchet exited 4 (REFUSED CARRY-LANDED) at code head befebd029dff38fd479f228bf80b2b6f883ec8b0, already pushed to refs/heads/handoff/r11-class-ratchet; prepr.sh clean (PRE-PR rc=0, PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1 after a full run whose only refusal was the body). The two carries land on the roster this seat may not write; the relay folds them and re-runs body_push.sh. Refused body kept at handoff-wip/r11-class-ratchet-body 566bac38c6a2410a0dd0590cf6ba911e5e6a4017.

```
$ bash tools/audit/seat/body_push.sh r11-class-ratchet BODY.md
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-CLASS-RATCHET at befebd029dff, 1 live, 1 dispatched carries, 0 refused
CARRY-MISSING R11-CLASS-RATCHET body item 056dfaa2: not in its brief or carries: '- `tests/closure.py strace_files` drops every `openat` that strace splits into `<unfinished ...>` / '
CARRY-MISSING R11-CLASS-RATCHET body item 41b40800: not in its brief or carries: "- `tests/class_ratchet.py`'s `inert_reads` is every tracked `.py` file (`n_finally_return.py` parses"
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-class-ratchet-body 566bac38c6a2410a0dd0590cf6ba911e5e6a4017
rc=4
```
