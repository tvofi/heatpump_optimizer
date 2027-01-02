Fix done: f6e6776b980f6d139786868f1c569652d688b91e

Group R13-STRESS-GUARD, all eight findings: D12-s1-72 (5249), D9-s3-01, -02, -71, -72, -73, -74, -76 (5365 to 5371). Code on refs/heads/handoff-wip/r13-stress-guard; BODY.md and TITLE.txt here. No product file changes and no budget is raised.

R13-STRESS-GUARD may open as a pull request after v12.0.1, with the cost below.

Seconds added to the gate: 207. tests/stress.py took 439 s at the base and 646 s here, each against itself, side by side on one 4-core box. It falls on pushes to main, the nightly, and pull requests that touch the speed check. The sweep's recorded cost is 3589 reference solves.

Can go ahead alone: cde2198ea1230903c9f518b6d4309b8fd0b5e2be, the combi rows of the setup matrix (5249). It adds no gate seconds.

What ran, all exit 0:
- At this head, or at a head that differs only in the closure row: doc_claims, class_ratchet, harness_headers, entities; stress.py under the closure recorder (157 of 157); the nine mutants of BODY.md; structure, no-copies, the pins (nothing to pin: no product line changed), ci_predict, prepr.sh scoped.
- At 75133833ceb49e8eefe526025ab5723472bdf314: features, cycle_lane, and stress.py against main. Since then: a comment, two self-checks of stress.py, the closure row.
- At 61c318de150d508036ccf0b631cb9476483c0078: the scripts that do not read stress.py, among them the seven features_ scripts, golden in drift mode, guard_pins, optimality, both card scripts. Nothing they read has changed since.
- The lead's server run at 0b1554c450 (suite only) had not published when this was written; its result is not used here.

Reds seen on the way, neither in a check or row this branch changes: shoulder/tariff+cycle read too cheap against its recorded ratio while the box ran 40 percent slow; the live reviewer saw summer/1z/space/valve over its 3.0x budget on another machine. Both compare with a ratio recorded elsewhere and can turn main red by themselves.

Reviews while working: all findings of both reviewers are repaired, or stated as a limit in the code and in BODY.md. Their last word, at 0b1554c450 and 75133833ceb4: no blocking finding.

For a decision, not taken here:
- Eight of sixteen kinds of house have no heating day solved whole. Their winter days cost 150 to 2600 reference solves each. Dropping rows that are on main could pay for some (shoulder/tariff+cycle, shoulder/tariff+pv, shoulder/pv+cycle, 610 together), and a dropped row is a raise to budget-raise-gate.
- The quick solve is printed and not graded, until the product has one (R13-QUICK-SOLVE).

Departures: the houses stand in tests/profiles.py, which the matrix checks and the speed check reads; BODY.md says why. tests/README.md changes in one number, so the body carries an Approval section.
