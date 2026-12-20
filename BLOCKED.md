# BLOCKED: fixer-r11-class-ratchet-pr (PR #4518)

Refusing command: `bash tools/audit/seat/body_push.sh r11-class-ratchet-pr <body.md>` (rc=1), last lines:

    review_packet: REFUSE carry-landed: carry 1 is cited as landed at 8793c4d6e5, whose roster entry holds 0
    review_packet: REFUSE carry-landed: carry 2 is cited as landed at 8793c4d6e5, whose roster entry holds 0
    review-packet handoff: no group at 57946a129e78, 0 live, 0 dispatched carries, 2 refused
    body_push: the review packet refuses this head at the handoff (above); answer each, push the code, then the body
    body_push: REFUSED REVIEW-PACKET
    body_push: refused body kept at handoff-wip/r11-class-ratchet-pr-body 22463ad01d2537a37026fee3523b979576c4baf8

The same refusal reads with the cite at roster tip `063a032bcd`.

Cause, not body-repairable: `review_packet.py handoff()` resolves the group with
`roster_lib.group_for_branch(roster, "handoff/<topic>")` and counts carries through
`roster_carry_reader([a.topic], ref)`, with topic `r11-class-ratchet-pr`. Group
`R11-CLASS-RATCHET` has `resume.branch: null`, so only the name rule can match it, and
`handoff/r11-class-ratchet-pr -> None`, `handoff/r11-class-ratchet -> R11-CLASS-RATCHET`
(`roster_lib.group_for_branch` at origin/handoff/audit-r11-roster `063a032bcd`). The
group's `carry` list holds 3 entries at both `8793c4d6e5` and `063a032bcd`, so carries
1 and 2 are on the roster; the packet reads 0 because it found no group.
Either repair is outside this seat: the roster's `resume.branch` for R11-CLASS-RATCHET
set to `handoff/r11-class-ratchet-pr` (the roster this seat may not write), or
`handoff()` reading `topic_grammar.handoff_topics("fix/" + topic)` as `gather()` does.

State at the stop:
- Code: `refs/heads/handoff/r11-class-ratchet-pr` = `57946a129e78f2ea423b3c32843c4aa0376c9932`
  (`db51f88bcf` + `tests/closures.json` re-derives of `tests/doc_claims.py` and
  `tests/entities.py` by `derive_closures.sh --single`).
- Body: kept at `handoff-wip/r11-class-ratchet-pr-body` `22463ad01d`; it passes
  `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` (PRE-PR 57946a129e78 rc=0, 2519 s) and the
  text-only rerun (rc=0).
- `node tools/policy/policy_lint.mjs` at the head: rc=0, `TOTAL: 0 error(s) across 58 policy file(s)`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
