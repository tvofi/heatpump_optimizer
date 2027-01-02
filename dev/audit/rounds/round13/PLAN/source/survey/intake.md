# Intake placement

851 rows in intake.tsv: 688 carry, 143 issue, 20 prework.
The carry count is 555 roster carries, 113 late-review lines and 20 missed-proposal rulings (P883-P902).

| home | live | done | obsolete | joins | all |
|---|---|---|---|---|---|
| actuation | 11 | 13 | 8 | 1 | 33 |
| card | 9 | 3 | 7 | 0 | 19 |
| ci | 20 | 2 | 4 | 0 | 26 |
| closeout | 3 | 0 | 6 | 0 | 9 |
| combi | 16 | 7 | 9 | 0 | 32 |
| cycle | 26 | 45 | 37 | 7 | 115 |
| gov-policy | 16 | 3 | 5 | 0 | 24 |
| gov-tests | 43 | 11 | 21 | 3 | 78 |
| gov-tools | 81 | 38 | 44 | 6 | 169 |
| nzone | 25 | 10 | 26 | 0 | 61 |
| plant | 18 | 6 | 4 | 2 | 30 |
| solver | 37 | 19 | 30 | 0 | 86 |
| surface | 23 | 6 | 10 | 1 | 40 |
| text-card | 4 | 0 | 2 | 0 | 6 |
| text-dev | 20 | 6 | 6 | 0 | 32 |
| text-docs | 19 | 0 | 3 | 3 | 25 |
| text-package | 9 | 8 | 9 | 0 | 26 |
| text-strings | 6 | 15 | 3 | 1 | 25 |
| text-tests | 5 | 0 | 0 | 0 | 5 |
| text-tools | 10 | 0 | 0 | 0 | 10 |
| all | 401 | 192 | 234 | 24 | 851 |
| help-page | 0 | 0 | 0 | 0 | 0 |

## Live product items that matter most to a house

- `R13-INTAKE-R12-RESIDUE#176`: Away: hot water is still planned while nobody is home, so a stated return can arrive cold.
- `R13-INTAKE-R12-RESIDUE#177`: Away reheat estimate ignores silent, quiet or fuse caps; water arrives short.
- `prework-learner-and-scope.md:2`: Home from absence to rooms at the lowest allowed temperature.
- `4451`: Rooms sink 0.5 to 0.8 K below the day temperature before the day ends.
- `4658`: End-of-plan heat valued about 30 % too low where the plan ends on the comfort floor.
- `R13-HOT-WATER-STEP#20`: Mixed combi tank with no answer is planned as layered; hot water suffers.
- `late-review-carries.md:119`: A combi store feeding the slab directly cannot reach 60 C while the slab draws.
- `R13-INTAKE-R12-RESIDUE#71`: Combi store with only a buffer probe never detects an unplanned charge.
- `prework-stale-and-restore.md:3`: A dead house or pump meter that never repeated is believed for ever.
- `prework-stale-and-restore.md:4`: A dead weather feed raises no notice and has no stand-in.
- `R13-INTAKE-R12-RESIDUE#94`: A pump with 0.3 kW resting draw: the house learner accepts nothing.
- `R13-INTAKE-R12-RESIDUE#92`: Self-modulating pump: readings are learned from before the pump is seen to follow.
- `R13-INTAKE-R12-RESIDUE#78`: COP slope defaults to 0, so an untouched house plans full power as free.
- `prework-learner-and-scope.md:3`: Learned heat loss absorbs internal gains when gains learning is off (the default).
- `R13-INTAKE-R12-RESIDUE#57`: A planned pause books no pump start, though the pump restarts below the gate.
- `R13-INTAKE-R12-RESIDUE#69`: Unreadable grid fee: the shown price and the planned price differ.
- `R13-INTAKE-R12-RESIDUE#68`: Price check omits VAT and surcharge; flat prices still publish about 20 % saving.
- `late-review-carries.md:41`: An edited buffer tank size keeps the old size's standing loss.
- `late-review-carries.md:14`: A floor with two emitter kinds stays at its nameplate values.
- `late-review-carries.md:76`: A zone's own night limit is ignored by zone groups.
- `late-review-carries.md:5`: The card shows a zone group by internal id, with no temperature or chart line.
- `4753`: Card chart shows a Fahrenheit reading with a Celsius unit.
- `4423`: Six setup and options errors give no figure to correct to.
- `prework-stale-and-restore.md:7`: An options save during a settings rewrite or reset can be lost.

Caveats: states come from the input texts and the GitHub issue list; product code was not re-measured.
Closed issues with no pull request named in the inputs are marked "closed on GitHub".
tandem/carry-audit/ holds three scripts and no rows.
