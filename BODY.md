# audit-r12-find-d14-s1

- **Seat**: `D14-s1` (`D14.M2`, `D14.M3`, `D14.M4`; axis: `open`, `prototype-only`)
- **Baseline**: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- **Round-12 cut**: delta since `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (`W` = 496 paths)
- **Coverage**: `D14.M2` 37/37, `D14.M3` 32/37 (5 API-blocked), `D14.M4` 32/37 (5 API-blocked)
- **Redispatched**: 62 items (`C1`-`C62`) answered
- **Counts**: 4 findings in `W` (`D14-s1-01`..`04`: 2 medium bugs, 2 low hygiene), 28 non-findings (incl. `docs/ecl110.md` outside the round-12 delta), 32 detector harnesses (96/96 runs `rc=0`, max `thread_factor=1.0348`), 7 leads routed to `D14-s2`
- **Handoff commit**: `29e929663ca24b9abaeecec325ac0c056183042b`
