# Deviations from the plan, 2026-12-11

Recorded under `orchestrator.md` section 2b. The plan, its revision 7 and the earlier deviation files stand for everything not named here. Every roster edit below went through the roster-drain queue (`roster_queue.py`) and landed on `handoff/audit-r11-roster`.

## Deviation (aa): `R11-OUTSIDE-HYBRID-SOURCE-P3` cut from P2 (2026-12-11T08:13Z)

| what | plan | now | reason |
|---|---|---|---|
| group | R11-OUTSIDE-HYBRID-SOURCE-P2 builds design `558aa60aa6` parts 2, E and 3 | P2 is done with parts 2 and E (#4202, merge `9fcab2c0e8`). Part 3 is a new group, R11-OUTSIDE-HYBRID-SOURCE-P3, which takes P2's 13 open carries verbatim. | #4202 shipped parts 2 and E only, by the orchestrator's split, and touches none of part 3's files. A done group keeps no open carries (owner ruling 2026-12-04: carries route to live groups). |
| edges | P4 after P2 | P4 after P3 | P4 waits on part 3 (P4 fixer stops `a3e6e403`, `e617243f`). |

## Deviation (ab): P3 split into P3, P3B and P3C (2026-12-11T09:12Z)

| what | plan | now | reason |
|---|---|---|---|
| group | P3 builds part 3 whole | P3 builds P3a: state, store domain, the two switches, the freeze rows; inert in production, about 300-350 lines. P3B (after P3) makes the source reachable: options, D7 refusals, entity reads, interval replay, docs. P3C (after P3B) builds the surface: payload, sensor, describe_setup, price-panel series. | The P3 fixer's stop `aa5ed1231a` (BLOCKED.md on handoff-wip/r11-outside-hybrid-source-p3) measured part 3 at about 600-750 production and text lines. That is above the brief's 400-line stop before a line is written. Its split proposal leaves each part independently mergeable, with a null control: mode unconfigured gives byte-identical output. |
| carries | P3 holds carries 0-12 | P3 keeps 3, 4, 9 and 10. P3B takes 0, 1, 2, 6, 7 and 8. P3C takes 5, 11 and 12 (moved verbatim). | As the proposal assigns them. |
| edges | P4 after P3 | P4 after P3B; P3C may run beside P4 | The proposal's ordering. |
| critical chain | outside #4001 | three serial parts in place of one | The orchestrator informed the owner in chat (ledger 09:13:53Z) and recommended accepting it: each part is smaller, and the P3a fixer is already fired (trig_01UxYGMn). |

## Deviation (ac): `R11-OUTSIDE-SLAB-STATE-KEPT` added (2026-12-11T07:54Z)

| what | plan | now | reason |
|---|---|---|---|
| group | none | R11-OUTSIDE-SLAB-STATE-KEPT, size M | Outside #4239 triage (handoff/r11-outside-intake-4239-triage `80839cdaa6`), verdict (a). No live group owned the seam. Outside items fold into the round (owner ruling 2026-11-13). |

## Deviation (ad): `R11-SEAM-MODE-LABEL-SPLICE` added (2026-12-11, roster queue key modelabel-new)

| what | plan | now | reason |
|---|---|---|---|
| group | carry 2 (`707f90bc`) of R11-SEAM-REASON-TEXT-SPLICE | R11-SEAM-MODE-LABEL-SPLICE, size S, #3798's class. Carry 0 is marked implemented by #4219 (`e6591256e9`); carry 1 moved to R11-D12-CAUSE-LANGUAGE-POLICY. | #4219 merged without the supply_hold.py mode-label site (`supply_hold.py:275`, `:314` at `e6591256e9`). A merged group keeps no open carries, and no live group owns supply_hold's issue text. |
