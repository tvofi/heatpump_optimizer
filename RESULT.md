# ciproxy-comms-selftest-1

Host: Linux cloud seat. Command: `bash seat_comms.sh --self-test` (seat_comms.sh from c6aa26fa4f7bdd2fb3749b5a7933360f609072cd, ROUND=12), after `ROUND=12 bash seat_comms.sh init ciproxy-comms-selftest-1` (rc 0).

    | git push-negotiation warnings (`fatal: expected 'acknowledgments'`, `--negotiate-only needs ...`) came from the box's git; each push fell back and succeeded, and every check below passed.

## Output

```
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
ok   null: before init, no comms ref
ok   init: the topic is round-scoped (fx -> r11-fx) and the comms ref exists
ok   hb: the line lands
ok   ckpt: the snapshot holds the edit and the untracked file
ok   ckpt null: an ignored file is not in the snapshot
ok   ckpt: the seat's own index is untouched (nothing staged)
ok   never touches handoff/<topic> or handoff-wip/<topic>
ok   inbox null: no inbox ref prints nothing
ok   send: an unknown command is refused, two land
ok   inbox planted: both commands print in order
ok   inbox: acks land on the comms ref
ok   inbox replay: nothing is re-acked
ok   resume: a re-fired seat restores its ACK log and finds its snapshot
ok   done: the final line lands, and the env file carried the topic into a fresh shell
ok   loop: a STOP command ends it
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
ok   loop: a final result ends it
fatal: --negotiate-only needs one or more --negotiation-tip=*
warning: push negotiation failed; proceeding anyway with push
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
ok   peek: a STOP numbered from 1 again in a new inbox is read, once
fatal: expected 'acknowledgments', received 'packfile'
warning: push negotiation failed; proceeding anyway with push
ok   the run is there before the STOP
ok   loop: STOP ends the detached run and says done to wait_for.sh
ok   null: a process that is no run of the box stays
ok   the record is published as it stood, with one verdict line, beside its other files
ok   the beat has ended with an ack
ok   null: a fixer told STOP is told, and nothing of its is ended or published
fatal: --negotiate-only needs one or more --negotiation-tip=*
warning: push negotiation failed; proceeding anyway with push
ok   send: counts on from the seat's ack after a deleted inbox
ok   fast-forward throughout: init's first commit is an ancestor of the tip
ok   a topic already round-scoped is kept (R11-VALVE-REFERENCE), a bare one is prefixed (rev-3659)
ok   a bad topic is refused
RESULT seat_comms self-test ok
```

rc=0

VERDICT: PASS
