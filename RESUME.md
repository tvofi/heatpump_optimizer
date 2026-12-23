# Part 1 must merge before this pull request

- Part 1: `befefe616ab1513366e0e18ea85930cedbb8ec01`, on `handoff-wip/r12-seam-structure-counters-r2-p1`, cut from c2f41ca8ac. One file, `tools/policy/field_coverage.mjs`.
- Why: `governance / policy-docs` grades with the base's copy of that file. It refuses the two new rows until main carries a census for them, and it refused a census without a row, so the registration needs its own pull request first.
- What part 1 changes: a census may carry a `pending` reason and is then printed, not run, until its row exists; the two censuses are registered that way; censuses of one instrument share its run on the unplanted tree.
- Order: open and merge part 1, then move this pull request's base onto it (merge main), then `policy-docs` reads the registration.
- No pull request was opened for part 1: this seat's brief opens none.
