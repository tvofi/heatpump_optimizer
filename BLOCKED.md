Question: R11-OWNER-SETUP-PROCESS-VIEW cannot be built as dispatched, because the approved design's other `after:` predecessor has not landed. Should this seat (a) wait for R11-OWNER-TWO-TANK-COUPLING-COP P2 to hand off and then stack on its head as well as #4321, (b) build P1 and P2 now with the coupling template reading "separate" for every install and acceptance (a) left pending (a departure from the design, which needs the owner's or orchestrator's ruling), or (c) be split per design section 1 (P1 M now, P2 L after the coupling keys)?

Refusing rule: dev/governance/roles/fixer.md step 17, "a group's architect note followed; a departure is raised, not made".

Evidence (seat fixer-r11-owner-setup-process-view, 2026-12-17):
- Approved design f60a68b943 (verdict 62e1ec56), section 7 Order: "`after:` R11-OWNER-TOPOLOGY-ROLE-SLOTS and R11-OWNER-TWO-TANK-COUPLING-COP P2". Section 2, plumbing templates: "on `two_tank_4way`, the coupling group's two keys, joined or separate". Section 6, acceptance (a) fixture: "tanks joined, with the heat-pump inlet at the joining pipe". Section 3, alternative 6: "This group owns the coupling keys. Lost."
- The dispatch stacks only on PR #4321 (R11-OWNER-TOPOLOGY-ROLE-SLOTS). Worktree = origin/main 173db73555 merged with #4321's current head 64bd3ba2a5 (it moved from the dispatched 6bf291d6c5).
- At that tree, const.py and topology.py define no tank-coupling, heat-pump-inlet or DHW-exchanger key. A search for COUPLING, JOINED, JACKET and EXCHANGER finds nothing; the only INLET hits are the DHW cold-water inlet keys (CONF_DHW_INLET_*).
- R11-OWNER-TWO-TANK-COUPLING-COP on handoff/audit-r11-roster 2499edc351: resume.stage "not-started", pr null. Origin has only design/, dispatch/ and handoff-wip/r11-owner-two-tank-coupling-cop (7920f642). It has no handoff/ ref and no PR.
- Without those keys: acceptance (a) bullets 1, 5 and 6 (top/bottom pipe, HP inlet T on the bottom pipe, returns to the bottom pipe), its "tanks separate -> 1" and "inlet at buffer bottom -> 5" perturbations, and the "coupling-key template read" mutation target have no input to read.

No code beyond the merge of #4321 was written. Nothing was pushed to handoff/ or handoff-body/.
