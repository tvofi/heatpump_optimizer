Study done

# One severity definition for finders, verifiers and the judge

## The definition (also in `DEFINITION.md`, with the edits to the other files)

**Severity**: answer two questions apart, then read the table. Rate what was shown, never the worst imaginable; a size nobody
measured counts as `noticeable`, and the finding says `size not measured`.
*Effect* on the household when it happens, the worst that applies:
- **harm**: equipment or building damaged; a safety function off (frost, hot-water hygiene, a temperature or fuse limit); user data
  lost for good; no heat or hot water until a technician comes; the host unreachable.
- **large**: a room over 1 °C off for an hour; hot water under 40 °C when wanted; 5 % or more cost over a season; over 6 compressor
  starts an hour for hours; no plan, or the pump not controlled as planned for days.
- **noticeable**: 0.3 to 1 °C; 1 to 5 % cost; shown information wrong enough to cause a wrong choice; any other feature that does not
  do its job; a solve over its D9 budget.
- **none**: less than that, or only wording, looks, structure or a learner's inner state.
*Reach*: **wide** = a common set-up, and it returns weekly in its season or at each use of the function; **some** = an uncommon
set-up, or seldom (an entity unavailable at the wrong moment is seldom, not a fault); **rare** = both, or two faults must coincide,
or no path in real Home Assistant was shown. Common = at most one of these off the reference (one zone, a hot-water tank, no valve,
no wood or solar, control by set-point): valve or tank layout, zones or emitter, pump control, wood, solar. Nothing else makes a
set-up uncommon: not currency, language, tank size, defaults or an option switched on. Except for harm, one step towards rare if it
corrects itself within a day, or the household is told and can undo it.
| effect | wide | some | rare |
|---|---|---|---|
| harm | critical | critical | high |
| large / noticeable | high / medium | medium / low | low / low |
| none | low | low | low |
A fault in what ships (code, blueprint, default) is rated so whatever dimension found it; a document as its effect if followed; a
test gap one level below the fault shown to get through; a tool, structure or class finding low unless it shows a live fault. D11 and
D13 use only this, never critical: high = an unreviewed or red change reached `main`; medium = a rule or check that nothing enforces
or proves, a wrong number decisions rest on, or a cost above its catch; low = the rest. Security is rated apart, for the owner only.

## What changed from the draft, and why

- **Two questions instead of one sentence.** The draft mixes size and spread ("in normal use on a common set-up, more than 1 °C"), so a rater has to weigh them in the head. Failure analysis in the car industry dropped the multiplied score for a table for the same reason [1].
- **Likelihood is kept; "silent" is not a level of its own.** ISO 14971 combines harm and its probability only [2]; the car industry's table gives detection the least weight [1]. So being told, or self-repair, lowers reach one step, and silence simply earns no step. Today's text makes every silent fault critical.
- **"Common set-up" can be counted:** at most one structural difference from a named reference, using axes of the D12 matrix. Nobody has usage figures, so this is a stand-in.
- **Without hot water or heat:** critical only if it takes a technician. If the household can switch the pump over by hand, it is large.
- **An unmeasured size counts as noticeable**, so nobody rates by imagination.
- **Rows for documents, tests, tools, D11 and D13.** Process findings are never critical, so that critical always means a home is harmed. D11's present critical becomes high.

## The limits and their reasons

| Limit | Reason |
|---|---|
| 1 °C | Half-width of the strictest comfort category in EN 16798-1 heating, 21 to 23 °C [3]. ASHRAE 55 limits a swing to 1.1 °C within 15 minutes, by a secondary source [4] |
| 0.3 °C, one hour | Kept from the draft: **a choice**. One study saw requests for change from 0.2 K too cold [5] |
| hot water 40 °C | Preferred shower water is about 38 to 41 °C [6]; the exact limit is **a choice** |
| safety functions: hygiene | Store at 60 °C, 50 °C at the tap within a minute [7] (workplace guidance). For cold rooms WHO names 18 °C, more for the old, children and the ill [8] |
| safety functions: frost, floor | Exposed pipes start to freeze at about -7 °C outside [9]; makers of outdoor units tell users to drain or use antifreeze when power fails [10]. Floors: 29 °C where people stay, 33 °C in bathrooms, 35 °C at the edge [11] |
| 6 starts an hour | **A choice.** Trade sources aim at 2 to 4 an hour; 6 is a forum figure [12]. I found no sourced limit per day |
| 5 % and 1 % cost | **A choice.** I found no figure for normal variation between one home's yearly bills. A careful measurement may itself be off by half of the saving [13], so 1 % can be shown only by calculation, never on a bill |

## How well raters agree elsewhere

- Bug reports describing the same fault had different severities in about 51 % of cases, in three large open projects [14].
- 68 % of security experts gave another severity when asked again nine months later [15].
- Two hospital teams analysing one process got total scores of 1165 and 4518, and none of the top five in common [16].
- What helped: one study of bug types went from a kappa near 0 to 82 % after the raters trained on the labels [18]. That is types, not severity. I found no study measuring clearer severity wording alone.
- Debian grades by consequence and by how many users are hit: critical breaks the whole system or loses data, grave makes the package unusable for most [19]. IEC 61508's risk graph asks its four questions one at a time [17].

## The test

Drawn from 922 surviving findings of round 13, medium and high three times as likely (one finding left out because I had seen its verdict). Sample A: 40 (seed 20270101); B: 20 new (20270102); C: 20 new (20270103). No severities or votes shown. Helpers saw only the definition and the findings. "Kappa" is quadratic-weighted: 1 is perfect, 0 is chance.

| Text and sample | Helper and me: same | kappa | Helper and judge: same | kappa | Two levels apart from the judge |
|---|---|---|---|---|---|
| Today's, A | 28 of 40 | 0.83 | 17 of 40 | 0.34 | 7 |
| Draft, A | 34 of 40 | 0.83 | 27 of 40 | 0.53 | 0 |
| New, first version, A | 35 of 40 | 0.82 | 25 of 40 | 0.43 | 0 |
| Today's, B | 12 of 20 | 0.76 | 8 of 20 | 0.32 | 3 |
| Draft, B | 15 of 20 | 0.75 | 12 of 20 | 0.27 | 2 |
| New, refined, B | 15 of 20 | 0.50 | 13 of 20 | 0.30 | 0 |
| **New, final, C** | **18 of 20** | **0.85** | **16 of 20** | **0.66** | **0** |
| New, final, C, cheapest helper | 14 of 20 | 0.44 | 14 of 20 | 0.32 | 0 |

The two helpers on C agreed on 16 of 20 (0.63). My own ratings matched the judge on 13, 27 and 28 of 40 (A: today's, draft, new) and 9, 15 and 16 of 20 (B).

**How to read this.**
- The new text is not shown to beat the draft on agreement between raters: 50 of 60 against 49 of 60. Kappa is no better than with today's text either.
- I wrote the definition, so I am not a neutral rater, and samples of 20 are small: one finding is five points.
- The judge is a comparison, not the truth. It worked from today's text, which has no limits.
- **Departure from the brief:** it asked for one refinement and 20 new findings. On B the helper fell to 15 of 20, mostly because it had to guess the reference set-up. I named the reference set-up in the text, and since that wording was untested, drew C. Today's text and the draft were not run on C, so C is not a like-for-like win.

Pairs two levels apart: today's text against the judge, 7 in A and 3 in B (helper); mostly silent faults that the text forces to critical. Draft: helper and me once in B, a pump left unable to cool (critical or medium); helper and judge twice in B, that one and the pump left without hot water. New text: none in any sample.

## Six worked examples

| Finding | Effect | Reach | Result |
|---|---|---|---|
| The comfort price is fixed in money units, so a plan at euro-sized prices costs 9 to 87 % more | large | wide: currency never makes a home uncommon | **high** (judge: medium) |
| Heat-loop sensor of a downstairs radiator is booked as upstairs floor heat; planned heating falls from 16.5 to 0 kWh | large | some: two zones and mixed emitters | **medium** |
| The chart's tooltip shows euro prices up to 43 % wrong | noticeable | wide | **medium** |
| The mode entity is unavailable just when the optimizer is switched off; the pump stays without hot water until someone changes it | large, not harm: no technician needed | some: seldom | **medium** (draft: critical) |
| One invalid number spoils the efficiency estimate until restart | large | rare: no path to it was shown | **low** |
| 381 of 909 refusals in the seat tools can be removed with the self-test still green | process | n/a | **medium** |

The first five were rated under the earlier wording of the new text, the last under the final one. On the fourth a helper said low, since it read an unavailable entity as a fault; the final wording settles that. None of the 80 came out critical. An invented case for comparison: the plan switches off frost protection in one uncommon layout gives harm and some, so critical.

## What remains a choice for the owner

1. The limits marked as a choice above, above all 0.3 °C and the two cost limits.
2. That D11's critical becomes high, so a process fault can never block convergence as critical.
3. That one structural difference still counts as common. Raters differed most here: an account with two homes, or an extra sensor, affects few homes but counts as common.
4. That a one-off action in the set-up counts as "each use of the function". Helpers asked about this, and the text does not settle it.
5. Whether "a few medium ones" in the convergence rule needs a number, now that more findings land in medium or low than in high.

## Sources and their limits

All four pages I tried to open were blocked from this box, so every figure above comes from a search engine's summary of the linked page, not from my own reading. Check a figure before quoting it elsewhere. 24 searches and fetches used. Not found or not searched: the text of IEC 60812, drift limits in EN 16798-1, severity labels of Kubernetes and Chromium, a maker's limit for starts.

[1] [AIAG FMEA](https://aiag.org/FMEA) · [2] [Johner Institute on ISO 14971](https://blog.johner-institute.com/iso-14971-risk-management/severity-harm-iso-14971/) · [3] [REHVA on EN 16798-1](https://www.rehva.eu/rehva-journal/chapter/european-standardisation-on-thermal-environment) · [4] [ASHRAE 55 summary](https://handwiki.org/wiki/Physics:ASHRAE_55) · [5] [REHVA, transient comfort](https://www.rehva.eu/rehva-journal/chapter/transient-aspects-of-thermal-comfort-according-to-the-en-16798-1) · [6] [shower study](https://www.mdpi.com/2073-4441/14/19/2940/htm) · [7] [HSE](https://hse.gov.uk/legionnaires/hot-and-cold.htm) · [8] [WHO guidelines](https://www.ncbi.nlm.nih.gov/books/NBK535294/) · [9] [ICC on frozen pipes](https://media.iccsafe.org/news/eNews/2014v11n3/techsvcs.html) · [10] [Dimplex manual](https://www.manualslib.com/manual/39985/Dimplex-Li-11ms.html?page=18) · [11] [Olesen, ASHRAE](https://inspectapedia.com/heat/Radiant-floor-heating-Oleson-ASHRAE.pdf), [EN 1264 lecture](https://stem.elearning.unipd.it/mod/resource/view.php?id=678055) · [12] [forum on cycle rate](https://renewableheatinghub.co.uk/forums/renewable-heating-air-source-heap-pumps-ashps/acceptable-cycle-rate/) · [13] [LBNL on Guideline 14](https://buildings.lbl.gov/sites/default/files/LBNL%20Guidance%20on%20M%26V%202.0%20savings%20claims%202019-06-30.pdf) · [14] [Tian and others 2015](https://ink.library.smu.edu.sg/sis_research/2830/) · [15] [Wunder and others 2024](https://arxiv.org/html/2308.15259v2) · [16] [Westgard on Shebl 2009](https://westgard.com/fmea-reliability.htm) · [18] [Islam and others 2019](https://arxiv.org/pdf/1906.01388) · [19] [Debian](https://www.debian.org/Bugs/Developer) · [17] [risk graph](https://www.techniques-ingenieur.fr/en/resources/article/ti593/evaluation-of-the-required-sil-level-of-safety-instrumented-functions-sif-sil-level-allocation-fic0542/v1/what-is-a-risk-graph-1)

## Summary in plain language

Every role now answers two separate questions: how much does the fault hurt the household, and in how many homes and how often does it happen? A small table turns the answers into critical, high, medium or low.

I tested it blind on 80 findings from round 13. Two helpers using the final text gave the same level as I did on 18 and 14 of 20 findings, never two levels apart. On 60 other findings a helper and I agreed 40 times with today's text, 49 times with the draft and 50 times with the new text. So most of the gain comes from the draft's measured limits. The new text removes the large disagreements with the judge, and covers documents, tools and tests.

Few findings become high: 3 of 60 for the helper, against 24 high or critical with today's text. The convergence rule therefore becomes easier to meet.

Still open: several limits are choices without a source; I could read the sources only as search summaries; the longer text needs room in `COMMON.md` or an approved raise; and the texts of 124 findings of round 12 must be found before the re-rating.
