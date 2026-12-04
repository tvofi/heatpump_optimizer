R11-INSTR-head-readiness part B (design 63adc2d194, section 2 B and section 5 rows "B dispatch" and "B confirm"): tools/audit/seat/bus.sh asks head_ready's table, through `merge_train.py classify --stage`, before it mints a reviewer's nonce and before it posts a merge verdict, and `confirm` reads its post back.

- `review_gate` is the one guard before every mint. `dispatch` calls it, and `dispatch-handoff` calls it once a pull request is known (`--pr` or a rekeyed line). Stage review answers ready or APPROVAL-OWED (mints), pending (`bus: PENDING <head> waits on: <names>`, rc 3, no nonce, nothing recorded), not ready (`REPAIR-OWED ... (cause: <cause>): <name>=<class>`, rc 5; a moved head refuses) or unreadable (refuses). `CHEAP_CHECKS`, `cheap_caller_ok`, `pending_checks` and `HPO_BUS_PENDING` are deleted: the review column's pending row replaces them whole (design note r4).
- `post_verdict` grades carry_head's head with `--stage verdict` and names the cause it refuses on.
- `confirm` ends in `confirm_post`. A signed verdict whose post was refused prints `BUS signed-not-posted <pr> <commit> <cause>` after its refusing line. A merge verdict reported posted is read back through `merge_train.py posted-verdict`; if the read-back does not find it, that line replaces `BUS posted`.

Departures from the design, raised here:
- dispatch-handoff asks at the pull request's live head, not at the handoff tip. tools/audit/seat/open_pr.sh builds the PR head as a row commit over a main merge over the code sha, so the handoff tip is never that head. Asked at the tip, the moved row would refuse every handoff dispatch that has a PR. The relay carries the handoff verdict to the live head, so that is the head graded.
- `confirm_post` prints no signed-not-posted line for post_verdict's "already posted" and replay refusals, which the design lists as causes. Both name a tree that did post, so the line would say something false.
- A read-back that cannot read (no `gh`, a stale-verdict reading) keeps `BUS posted` and says so on stderr. It never prints signed-not-posted, because unread is not the same as absent.

## Head

`27cbaf896af9fb1257739032fcccb39c78875d94`, merge base 60bf20fb40 (origin/main at e648b60aae, 2026-12-03T23:24:28+01:00). The repair commits since 84b5bdb2506fed366152cf0727f6a0da91d4e855 add or regroup only self-test assertions in tools/audit/seat/bus.sh; production lines are unchanged since 84b5bdb250, where the figures below were taken, bar the ones re-taken at 27cbaf896a and named so.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --in-place --diff $(git merge-base origin/main HEAD)...HEAD --spec <spec> --cmd 'bash tools/audit/seat/bus.sh --self-test'`. The spec has five hand mutants, because bus.sh is not a `.py` file and `--list` draws none:

    PROOF mintguard: killed by tools/audit/seat/bus.sh, which the diff changed; green on the head and on an inert edit
    PROOF readback: killed by tools/audit/seat/bus.sh, which the diff changed; green on the head and on an inert edit
    PROOF handoffgate: killed by tools/audit/seat/bus.sh, which the diff changed; green on the head and on an inert edit
    PROOF stageverdict: killed by tools/audit/seat/bus.sh, which the diff changed; green on the head and on an inert edit
    PROOF signednotposted: killed by tools/audit/seat/bus.sh, which the diff changed; green on the head and on an inert edit

The five mutants:
- mintguard: review_gate's pending `return 3` becomes `return 0`.
- readback: the read-back's not-found pattern matches nothing.
- handoffgate: dispatch-handoff's `review_gate` call becomes `true`.
- stageverdict: post_verdict's `--stage verdict` is dropped.
- signednotposted: the signed-not-posted printf is deleted.

Each PROOF carries an `ADVISORY rule C` line. The driver reads added lines from Python files only, and a shell line is never "added" to it. The `# mut:` markers name the mutated lines.

The five PROOF lines were taken at a5dd021501ad7716fc3807460ca5003b690e61d5, the first commit. The two commits since then edit only comment lines and the self-test's probe form (here-strings), not the mutated lines. The self-test re-ran green at the head.

The archive-copy form printed `VACUOUS ... rule B` for all five: the self-test exits 1 outside a git checkout. That is why the proof uses `--in-place`.

Review round 1 found a sixth mutant surviving: snp-rc0, `confirm_post`'s refused branch `return 1` becoming `return 0` (the line printing `BUS signed-not-posted <pr> <commit> <cause>`). tools/audit/seat/cloud_relay.sh reads confirm rc 0 as POSTED, so the exit code is load-bearing. The repair captures confirm's rc on the poster-refusal arm and asserts `[ $rc != 0 ]`, as the read-back arm already does; the card C8 not-ready arm gets the same assertion. Applied by hand (`sed '1045s/return 1$/return 0/'` in a detached worktree, the mutant diff is that one line), `bash tools/audit/seat/bus.sh --self-test`:

    at e36bc0dad5 (round-1 repair head): bus self-test: 252 checks, 1 failed  (FAIL part B: a poster refusal after the signature ... and confirm exits nonzero)
    at ef15214356 (null control, the pre-repair head): bus self-test: 252 checks, 0 failed, rc 0

Review round 2 found the card C8 arm's first compound (`[ $rc != 0 ]`, the not-ready output, nothing in state/posted, calls unchanged, no `BUS posted`) followed by the signed-not-posted compound before one `expect`, so that expect read only the second compound's status. The repair joins the two compounds with `&&` into one expect. Each mutant applied by hand in a detached worktree at 27cbaf896a, `bash tools/audit/seat/bus.sh --self-test` with HPO_BUS_STATE unset:

    head (27cbaf896a):                                            bus self-test: 252 checks, 0 failed, rc 0
    c8-dead (line 1811 `[ $rc != 0 ]` -> `[ $rc = 0 ] && false`): bus self-test: 252 checks, 1 failed, rc 1  (FAIL card C8: a merge verdict at a head the verdict stage reads not ready ...)
    snp-rc0 (line 1045 `return 1` -> `return 0`):                 bus self-test: 252 checks, 2 failed, rc 1  (FAIL card C8 ...; FAIL part B: a poster refusal ... and confirm exits nonzero)

At 09960176bf, the pre-repair head, the c8-dead mutant printed `252 checks, 0 failed` and snp-rc0 failed the poster-refusal arm only (review round 2's evidence). At this head snp-rc0 also fails the C8 arm, whose rc assertion is now read.

## Null control

Control tree: base production with the head's self-test, built by `{ git show a5ce51741d:tools/audit/seat/bus.sh | sed '/^self_test() {/,$d'; sed -n '/^self_test() {/,$p' tools/audit/seat/bus.sh; } > /tmp/bus.sh && cp /tmp/bus.sh tools/audit/seat/bus.sh && bash tools/audit/seat/bus.sh --self-test; git checkout tools/audit/seat/bus.sh`. It prints `bus self-test: 252 checks, 15 failed`. The head prints `252 checks, 0 failed`.

The 15 control failures:
- the six new dispatch arms;
- the three dispatch-handoff gate arms;
- the C8 arm, which reads the verdict stage and the signed-not-posted line;
- the poster-refusal and read-back signed-not-posted arms;
- the three automatic-carry arms, whose refusal text now names the cause.

Each arm has its own null control:
- Part B's stated null control: a head the stub classes red-introduced gets REPAIR-OWED rc 5 and records nothing, at head and at base.
- The same dispatch at a ready head mints. Two arms assert this: `null control: the same dispatch at a ready head mints and records` and `null control (part B): the same handoff dispatch at a ready pull-request head mints and records`.
- A poster that succeeds prints `BUS posted` (`confirm signs the proposal onto verdict/<pr> and posts it once`). No signed-not-posted line appears on any posting arm.

## Figures

- bus.sh self-test at head: 252 checks, 0 failed (`bash tools/audit/seat/bus.sh --self-test`), re-taken at 27cbaf896a.
- Control: 252 checks, 15 failed (the command under Null control).
- bus.sh production lines, counted as the lines above `self_test() {` (`grep -n '^self_test() {' tools/audit/seat/bus.sh`, less one): 1229 at the merge base, 1242 at head, +13. Design note n1 (net lines must fall) is not met. The cheap-check wait and `dispatch`'s inline classify case move out: 47 lines deleted. Read-back, signed-not-posted and the handoff gate add new behaviour, with no older copy to delete. Item n1 is answered here: the orchestrator decides.
- bus.sh self-test wall time (design note r5), via `/usr/bin/time -f %e bash tools/audit/seat/bus.sh --self-test`: base 93.7 s (250 checks), head 92.9 s (252 checks), same host, one run each, timed by `date +%s.%N` around the command.
- Scoped gate: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 1 script(s) run, 37 scoped out` and selects tests/doc_claims.py, which passes.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- Readers of the deleted names: `git grep -n 'HPO_BUS_PENDING\|CHEAP_CHECKS\|pending_checks' -- . ':!dev/audit' ':!dev/programme'` prints nothing at head.
- Consumers of dispatch's exit code: tools/audit/seat/cloud_dispatch.py `_bus_dispatch` treats any nonzero code as a Refusal, so PENDING rc 3 refuses the cloud mint, as HOLD rc 3 does today. tools/audit/seat/cloud_relay.sh reads only the `bus-nonce:` line, so a PENDING dispatch opens the ledger `dispatch` owed line, as every refusal does today.

Carries re-measured at the dispatch head:
- Carry 1 (a reviewer minted on an unready head) reproduces at base. The control's pending arm mints there.
- Carry 2 (signed and never posted) reproduces at base. The control's poster-refusal arm prints no line naming the state.
- The part-A statement "bus post_verdict proceeds on rc 0, 3, 4" still holds. At the verdict stage, pending answers ready (rc 0) and approval answers rc 4.

Carry 3 (three classifiers): this part removes bus.sh's second pending read, `HPO_BUS_PENDING`. `git grep -n 'HPO_BUS_PENDING' -- tools` prints nothing at head. bus.sh's `HPO_BUS_CLASSIFY` stays its stub hook. The one hook for all five F2 hooks belongs to design section 2 A, and that part did not build it (`git grep -o -h '[A-Z_]*CLASSIFY:-' -- tools/audit/seat | sort -u` at head still prints the four shell hooks). The packet, relay and merge hooks belong to parts C and D.

Carry 4 (the packet and the train read a head differently) is wholly parts C and D's (design section 1). This part changes no line of review_packet.py, queue_pre_flight.py, merge_train.py or merge_pr.sh: `git diff --stat $(git merge-base origin/main HEAD)...HEAD` names only bus.sh and its instrument entry.

Carry 0's counts were not re-measured (design F4). The flow board and the ledger live under the orchestrator host's state directory, which is unset in a cloud seat.

## Red checks

none

## Forward-carry

- Item n1 (net bus.sh lines): +13 production lines, answered under Figures for the reviewer and the orchestrator; no later stage's work changes. Carry: dismissed: answered in this body, no later stage reads it
- The single classify hook (design section 2 A, last bullet) is not on main: `HPO_BUS_CLASSIFY` stays bus.sh's stub hook, and this part adds `HPO_BUS_POSTED` for the read-back stub. The unification belongs to this group's later parts (C, D, E), which are dispatched at this handoff from the same design. Carry: dismissed: the approved design already assigns it to this group's later parts

## Friction

none

