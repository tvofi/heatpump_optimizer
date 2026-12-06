# BLOCKED: body_push.sh refused CARRY-LANDED (exit 4)

Seat fixer-r11-reintake-test-barriers, group R11-REINTAKE-test-barriers.
Code head: 15c2b60ee80a9912e223e3ee200c469dc7b5b864 on refs/heads/handoff/r11-reintake-test-barriers.
Scoped prepr at that head was clean (`PRE-PR: 15c2b60ee80a... rc=0`).
The refused body is kept at handoff-wip/r11-reintake-test-barriers-body a0edcdefd6e459f4af0c8c1f865cf734cd8cafc0.

Refusing command: `bash tools/audit/seat/body_push.sh r11-reintake-test-barriers <BODY.md>`

Last lines:

    review-packet handoff: R11-REINTAKE-test-barriers at 15c2b60ee80a, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-REINTAKE-test-barriers body item 65a7bbd5: not in its brief or carries: "- D13-s3-02's open part reproduces at this head: the `instrument-self-tests` drift step (`tools/ci/s"
    CARRY-MISSING R11-REINTAKE-test-barriers body item 573ebc4b: not in its brief or carries: 'brief-carry-marker: contradiction: the brief names the D13-s3-02 destination as `Carry: D13-s3`, and'
    CARRY-LANDED: 2 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-reintake-test-barriers-body a0edcdefd6e459f4af0c8c1f865cf734cd8cafc0

Why the two carries name this group: the brief gives the D13-s3-02 re-measure the marker `Carry: D13-s3`, and carry_audit.py refuses it (BAD-DEST: D13-s3 is not a group of the roster or of origin/handoff/audit-r11-roster 88761ac040). No roster group stands for the round-end instrument triage. fixer.md allows `Carry: <own group>` for a pending owner or orchestrator ruling, so both items (the Forward-carry and the Friction line) name R11-REINTAKE-test-barriers. The relay folds them, or re-routes them to a triage destination, and re-runs body_push.sh.
