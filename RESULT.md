INCOMPLETE. Law T is built as you decided; the full grid, pins and gate are running. One consequence needs your eyes now.

**The repair acts only where the pump's heating start hysteresis is read** (`space_hysteresis_entity`, optional). Without it the law writes exactly what the merge base writes, and #5064 stays as it is on that installation. Please check that the reporting installation has this entity set; issue #5064 does not say.

Why not the configured lift instead: with the lift "as it stands" as the hysteresis, 200 sampled cells against the merge base with the same lift:

| configured lift | cells with more starts | worst, starts in 2 h |
|---|---|---|
| 2 K too small | 0 | - |
| right (start hysteresis + 0.5 K) | 9 | +3 |
| 2 K too large | 40 | +14 |

The lift only says the hysteresis is not larger. Its default of 5 K says nothing. So I took the merge base's value there, by your "when in doubt".

Sample of 300 cells with the hysteresis read: more energy 0, more starts 0, ceiling 0. Issue case with a sensor 0.8 K off, 3 h: 2.24 kWh against 7.76 on the merge base. A 2 K step with a 2 K hysteresis is not repaired, by your resolution rule.
