Question: this group's roster entry requires an approved design before any fixer; none exists. Dispatch a designer (or rule that a fixer designs it) before re-dispatching this seat?

Seat: fixer-r11-d12-twozone-no-lower-learner, group R11-D12-TWOZONE-NO-LOWER-LEARNER, base edae518476f1ae787407ca818df01437cad956bb.

Refusing evidence (fixer.md step 17: "a group's architect note followed; a departure is raised, not made"):

    $ git show origin/handoff/audit-r11-roster:dev/programme/rosters/wave-r11-groups.json  # group R11-D12-TWOZONE-NO-LOWER-LEARNER
    "architect_note": "",
    "resume": {"stage": "not-started", ...
     "next_step": "designer (opus) note at design/r11-d12-twozone-no-lower-learner; design review; fixer only on Design review: approve"

    $ git ls-remote origin | grep -i 'design/r11-d12'
    7c608c8851e74c05e4c6416b3d94b25afd60220e	refs/heads/design/r11-d12-cause-language-policy
    b14475995a9b426ce908e9535a9007990b3fdd11	refs/heads/design/r11-d12-clamped-caps
    ec9e6994aae42d944801992aeafe4f0de571e34e	refs/heads/design/r11-d12-no-indoor-learners
    3047aee67ef61316321c0c2278324dca55604fb5	refs/heads/design/r11-d12-wood-plant
    (no design/r11-d12-twozone-no-lower-learner, so no `Design review: approve` exists)

The brief itself opens "Design first (a product choice, not a gate)" and names its two candidate shapes "for the designer": freeze the house learner on two-zone installs with no lower sensor, or carry the modelled lower zone between cycles. Choosing between them is the designer's job, so this seat has written no code. The inbox's only command (CMD 1) was a NOTE with an empty body.
