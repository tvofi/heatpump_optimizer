# m4-issues — six open issues ahead of the v12.0.0 records merge

Measured at main `5f85c2f174` (release on it: v11.3.5), roster `5d6f3f166d`, first-merge candidate `a5b4956115`. 30 December.

| issue | asks | main has | group (roster stage) | disposition |
|---|---|---|---|---|
| #4942 combi plan goes over a lower power limit | no step over the step's limit; a test holds it, fails on v11.3.0; non-combi plans keep | **Done.** Code `b9807ffb91` (in #4952, `9021428bab`): `optimizer.py:4441` `space_power = self._limits.beside(...)`, `dhw_charges.py:187-192` caps the sum at min(p_max, `power_caps_extra`). Test: `tests/setup_outcomes.py:2085` `check_combi_cap_4942`, added `7ac9786796` (in #4967, `3aa34f9a3c`). Both in v11.3.4. | R12-SEAM-solver-tank-credit holds it in `issues` (in-progress); test half R12-OWNER-SETUP-TESTS (carries-open) | **Close**, naming #4952 and #4967, release v11.3.4. Residual below. Not an M4 dependency. |
| #4932 combi option leaves rooms cold when the tank is separated | (1) setup help and `docs/configuration.md` say mixed tank only; (2) in the separated plant combi-on is no colder than two tanks; (3) mixed tank unchanged | (1) **done**: `docs/configuration.md:1358`, `strings.json:1232` (`9a4a86d05f`, in v11.3.1). (2) and (3) **not done**: nothing on main models a separated combi store | R12-OWNER-COMBI-LAYERED (design); P0 (done, text) | **Stays open** under R12-OWNER-COMBI-LAYERED. Propose adding 4932 to that group's `issues` (no group lists it). |
| #4978 friction: harness | a disposition: change the keying rule, change future bodies, or refute the count | no commit disposes it | **none**: no roster text names it | **Open, no home.** Propose wiring into R12-CLASS-CLOSE-GOV (holds #3313, #3369, #3656, #3961), or close as refused with a reason (owner's or triage's call). |
| #4979 friction: fixer.md | same | nothing: no commit to `fixer.md` since filing; the earlier close cited `60032bc8eb` (26 Dec), which predates the issue (filed 28 Dec); reopened 30 Dec | R12-CLOSEOUT-CLEANUP carry only (carries-open) | **Stays open.** Same proposal as #4978. |
| #4980 friction: gate-scoping.md | same | same, for `gate-scoping.md` | same | same |
| #3394 programme record | nothing to deliver; merge lines and beats post here | in use; 1393 comments (cap 2500); last line #5028 | named by R12-GOV-record-contracts (done) as the record, not as work | **Standing record, stays open.** `closeout.py` takes it as `--successor 3394`. |

## What this means for closing the round

- `closeout.py` step 4 refuses while any open issue other than `--successor` is outside its exempt set. #4932, #4942, #4978, #4979, #4980 are all outside it today. Closing #4942 removes one; wiring #4978-#4980 into a post-closure group removes three.
- R12-OWNER-COMBI-LAYERED is at design and is **not** a post-closure group, so the closeout `--apply` refuses until it is built, or the roster moves it (post-closure or a ruled stage). That is a roster decision to take before M4.
- The roster still shows R12-SEAM-solver-tank-credit `in-progress` (branch `handoff/r12-fix-solver-tank-credit-r2`) although #4942's repair is on main. Its other issue (#4941) was closed by #4952. Propose setting its stage to match.

## Open issues that no group names

Outside the six: **none**. 98 issues open (REST, pull requests removed); the only ones in no group's `issues` field are #3394, #4932, #4978, #4979, #4980.

## Evidence for #4942

The issue's own script, run at three trees (steps over the 3.0 kW limit / highest heating + hot water):

| tree | 300 L combi | 500 L combi | null, two tanks |
|---|---|---|---|
| v11.3.0 `bb113e71a6` | 24 / 6.0 | 9 / 6.0 | 0 / 3.0 |
| main `5f85c2f174` | 0 / 3.0 | 0 / 3.0 | 0 / 3.0 |
| `a5b4956115` | 0 / 3.0 | 0 / 3.0 | 0 / 3.0 |

The issue states 14 steps for the 500 L house; this box counted 9 at the same commit (same maximum).

`check_combi_cap_4942((6,))` on main: `max_tot 3.0, over_cap 0.0, over_max -2.0, ok true`.

Residuals: the test drives one matrix house (row 6) through the coordinator and quiet windows, not the two houses of the issue, and no `tests/features*.py` check of the combi sum sets a lower limit (the two-house checks at `tests/features_dhw.py:970-992` set none). The test was not run against v11.3.0 code. The issue's "every house of the test matrix with a combi tank" was not measured here.

## Not measured

- `policy_lint.mjs --stats` for the three friction keys did not finish within 200 s in this box, so the current counts are not re-derived; the dispositions do not rest on them.
- #4978: "nothing disposes it" rests on the roster and the plan of record naming it nowhere.

## Draft closing text

**#4942**

> Repaired on main by #4952 (`9021428bab`, commit `b9807ffb91`): the sum of heating and hot water is now kept under the step's own limit (`dhw_charges.py`, `PlanLimits.beside`). Held by `tests/setup_outcomes.py` `check_combi_cap_4942`, added in #4967 (`3aa34f9a3c`). Released in v11.3.4. The issue's script gives 24 and 9 steps over the limit on v11.3.0 and 0 on main. Residual: the test covers one combi house of the matrix, not both houses in this issue.

No closing text for #4932 (stays open), #4978-#4980 (no named merge) or #3394 (standing record).
