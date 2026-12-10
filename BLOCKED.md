Question: R11-OUTSIDE-HYBRID-SOURCE-P4 needs design parts 2 and 3 (group R11-OUTSIDE-HYBRID-SOURCE-P2, PR #4202) on main before it can start. Should the roster add R11-OUTSIDE-HYBRID-SOURCE-P2 to this group's `after:` and re-dispatch once #4202 merges?

Base: origin/main 6ece58f66ebfe19fca2fc3d76ff3616821c59c79 (#4067 merged). No code was written.

Why part 4 cannot be built here:
- The design (design/r11-outside-hybrid-source 4f7c96badd, section 9) orders the parts 1 -> 2 -> 3 -> 4, one after another. Part 4 subtracts the fuel that part 2 plans (the optimizer's fuel term, the result's fuel cost and source schedule) and pins the D7 refusal of the mode that part 3 adds (options, cost and availability entities, `config_flow.py` refusals).
- At the base, none of those exist:
  `git grep -n -i hybrid origin/main -- custom_components` matches only thermal_model.py (4 lines), valve_store.py (3) and sysid.py (1) -- part 1's law. config_flow.py, optimizer.py and ledger.py: 0 matches.
  Control: the same grep at FETCH_HEAD of handoff/r11-outside-hybrid-source-p2-red2 matches optimizer.py once, so the grep does find the term when it is present.
- PR #4202 (R11-OUTSIDE-HYBRID-SOURCE-P2, parts 2 and 3), from `gh api repos/tvofi/heatpump_optimizer/pulls/4202`: state open, draft, merged false, mergeable_state dirty, head 897b9d9977.
- The roster at handoff/audit-r11-roster fe0875671c lists R11-OUTSIDE-HYBRID-SOURCE-P4 `after: [R11-OUTSIDE-HYBRID-SOURCE, R11-OWNER-WOOD-COST-SAVING]`. It leaves out R11-OUTSIDE-HYBRID-SOURCE-P2, whose resume note says "part 4 is R11-OUTSIDE-HYBRID-SOURCE-P4".
- Building parts 2 and 3 in this seat would take on a live group's seam (#4202) and go past the fixer's scope of 400 lines.

Carries 0-2 in the brief (#4067 items 1199c51d and 733abed6, P2 item 2acc8dde) are still pending for this group. None was acted on.
