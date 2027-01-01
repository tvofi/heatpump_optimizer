"""Builds REPORT.json and REPORT.md of verify-D5-1 from the logs. Run: python3 build_report.py <FINDINGS.json>"""
import json,re,sys,os
H=os.path.dirname(os.path.abspath(__file__)); L=H+'/logs/'; rd=lambda f:open(L+f).read()
F=json.load(open(sys.argv[1])); v2=dict(re.findall(r'v2_finding_(\d+)=(\d+) of',rd('v2_units.txt'))); tr=dict(re.findall(r'RESULT finding_(\d+)=(\d+)',rd('truth.txt'))); seam=dict(re.findall(r'seam_(\d+)=(\d+) rows',rd('v3_seams.txt')))
MD="units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py"
S={ # id: vote, severity, value, independent, reach, attacks
'01':('weaken','low',10,'10 of 12 places hold when each quote is read against its source','A reader of the docs meets them; no runtime path.',"Two of the 12 rows fail. (a) configuration.md 'when the pre-fill offer is switched on' is true: it describes the page after the optional-sensors screen, and line 30 already says Quick setup offers the pre-fill first; the harness only tests that the quick path exists in config_flow.py. (b) README 'the same options page' resolves: the frequency sensor and its lowest/highest range are both on Power and solar sensors; the harness only tests that 'compressor frequency' occurs in configuration.md (6 hits). Weakest of the ten kept: the AI Task entity is preselected where only one exists, so 'unless you pick an entity' is wrong though submit is still needed. Same ground as D5-s1-02 for the pre-fill order."),
'02':('verify','low',7,v2['02']+' of 7 by v2_units.py; executed: the quick path opens device_prefill first and then quick_setup (v2_behaviour.py)','Real config flow, every first setup on the recommended path.','5 of the 7 units carry the titled fault; d67697d905 is a wrong menu position (third page, not second) and 25cf989882 is the whole-file unit repeating the others, so the distinct sentences are 6. Consequence is confusion on one screen, not a wrong setting: low stands. D5-s1-01 names one sentence of the same fault.'),
'03':('verify','medium',9,v2['03']+' of 9; 7 behaviours executed, all contradicting, each with a control: Off writes the mode select and the hot-water set-point; in Cooling the four night registers and a 45 Hz frequency are written; with No cooling circuit, Observe and Off write Heating; a circulation pump found off is handed back off; a blocked idle step writes DHW','Yes: pump duty Control, frequency Control, or No cooling circuit, all ordinary options. _command_frequency and _write_night_schedule are reached from the cycle and the step tick with no cooling guard upstream; no stub behaviour is involved.',"What the house does wrong: a household cooling in summer with frequency control on has its compressor frequency written by the heating plan while the docs promise nothing is written; nothing stops it but turning the control off. The other units mislead without acting against the user: the Off write comes at the switch-off, before a hand change, and configuration.md:1137 tells it; the No cooling circuit write is told at :1176, so the two Observe/Off sentences are contradicted by a documented exception. Medium holds on the cooling sentence alone. The missing cooling guard may be a product fault of D16's, not only a docs one."),
'04':('weaken','low',5,v2['04']+' of 5; executed: a power meter alone gives cop_measured False and not_measurable, a power and a heat meter give True, a COP sensor without heat gives a measured state','Yes: any install with a power entity and no heat reading.','The title fits only 2 units (4f325978e8, 401bc82ee0). The other 3 err the other way: they deny a measured COP that a COP sensor, or flow with two probes, does give. What the house does wrong: nothing, plan and money are unchanged. What stops it: the Health tab says the COP cannot be measured, and how-it-works.md:1292 states the heat meter. A possible needless meter purchase is the whole cost: low.'),
'05':('verify','medium',5,v2['05']+' of 5; executed: bottom probe alone free_heat_kw 0.0, top alone 2.0, both 2.0; a hot top (85) over a cold bottom (30) leaves a 10.5 K surplus, not spent','Yes: the wizard accepts a bottom-only wood tank probe.','What the house does wrong: with only a bottom probe the burn is credited no free heat, so the pump buys heat the fire already gave, at every burn. Workaround: add the top probe; setup.md:246 says the bottom alone gives no estimate. Bounded cost with a workaround is medium. 2 of the 5 units are about stratification, a separate and harmless misstatement.'),
'06':('verify','medium',2,v2['06']+' of 2; executed (v2_flow06.py): an untouched review form writes price_weight 1.0 -> 2.5, a cleared one writes nothing','Yes: Home Assistant fills suggested_value into the form, so an untouched submit sends the proposals.','What goes wrong: a user who submits the page unchanged to decline saves every proposal, and the document told them nothing is written. Needs the AI assistant used first, and each value can be set back: medium, not higher. The second unit (comfort temperatures never proposed) is reachable only with room thermometers configured, where zones carry day_c and night_c.'),
'07':('verify','low',5,v2['07']+' of 5; executed: SLAB_INTERCEPT_PRIOR_SD_KW is 0.1, and the run uses identify_slab whenever the plant declared a slab pair, which seeding sets','Yes, a live experiment.','The one-state fit still exists, so the text describes code, but not the code a live experiment runs. Explanatory text; no setting follows from it.'),
'52':('verify','low',183,'168 units in 23 files with own reader and splitter (sentence ends at . ! ?); 83 units in 15 files under the definition the finding states (: and ; always split)','Not a runtime path; readers of the source.',"The stated metric does not match the harness: mech.py splits at : and ; only before a capital, backtick, quote or bracket, so many ':'/';' joins count as one sentence. Under C5's own wording (a sentence over 40 words) my 168 supports the phenomenon and its four main files (optimizer, stamp, env_drift, structure). Part of it is metric tables and usage blocks inside docstrings, which are long only to a splitter."),
'53':('verify','low',10,'10 of 10 read by me with the statement beneath them','Not a runtime path.','All ten say what the name and signature say (Initialize the optimizer. on __init__, Time step in hours. on dt_hours). No docstring lint that would refuse the deletion was found at the root. The screen is a word-overlap test, so 10 is a floor.'),
'54':('weaken','low',2,'2 of 4 meet C4 when read: features_plan.py#9d8b4eca4a and replan.py#791d0ace8d','Not a runtime path.','The other two state a reason that deletion loses, which C4 excludes: arch_score_head.py#fd246efbc5 says why the table is empty (the write goes to a new context, which is no site), and replan.py#3519b45419 says why no mutation covers the admission order and which arm pins it instead.'),
}
N={'08':'The two notices are only ever cleared; a reader waits for a notice that cannot come. One loop holds all retired ids.',
'09':'Executed for 09f83e7379: with a EUR feed on a SEK instance the figure currency is EUR.','11':'Executed for 4: HUF bound 500, combi hot-water edge from the buffer, switch alone is on/off, a mode set by anybody is marked own. No unit changes what the house does; 6a117f9d52 and 51346b7059 are the two a user could act on.',
'12':'35 units is a large count of small misses; none has a wrong money figure. The planning wait is bounded by the interval plus 1800 s (coordinator.py:3959), read in code.','14':'Executed for 4: weekly fuse advice, 8 kW beside a 9 kW peak bills above 4.0 kW, draw labels carry no day type, 20 C idle floor. 65af954395 misstates when a peak costs money, the strongest unit here.',
'15':'8 pictures for the screens named; 8 temperature fields, not 7.','16':'Hook run: a subshell cd followed by git pull is let through (exit 0) where a bare git pull is refused (exit 2).','19':'Self-test run on two copies: with the red stub kept both arm cases still pass, so the comment that they fail with rc 2 is wrong; 19 helper cases pass before the end-to-end ones here (20 by the finder, one is skipped or counted apart), not 13.',
'22':'168fe97d51 is the weakest unit: its text half-covers the re-solves, and only the served-space run is plainly missing from it.','30':'Half true: the real clock does trip the fallback, but it is later than the first sample, not earlier.',
'34':'Executed for 3: a byte-identical inherited list passes, MAY_DRIFT_ALLOWED holds 3 more names than listed, two rewritten shape lines are both kept.','35':'b3cd8eb71d: the rounds are _DESCENDED_PRICING_ROUNDS + 3 = 9.','49':'Executed: substantive() is True on a whitespace-only change to a code line. 4 of the 15 units are one fault (batches, not fixes, drive the patch cadence). No XS in the r10 to r13 rosters.','50':'The list named unmeasured is built nowhere in the script.','37':'The cited line numbers are the easiest to refute and all moved.'}
V=[];T=[]
for x in F:
    k=x['id'][-2:]; c=x['class_guess']; fv=x['evidence']['value']
    if k in S: vote,sev,val,ind,reach,att=S[k]
    else: vote,sev,val,ind,reach,att='verify','low',int(v2[k]),f"{v2[k]} of {fv} units by v2_units.py",('The sentence is read by users of the documentation; the code it misdescribes is production code.' if x['files'][0].endswith('.md') else 'Not a runtime path: a comment or docstring, read by developers.'),N.get(k,'Each clause was read beside the code it describes; no unit came out true.')
    rep={'01':'12 places','52':'183 units; 184 with the plant','53':'10; 10 -> 2 perturbed','54':'4; 4 -> 2 perturbed'}.get(k) or f"{tr[k]} units; 0 under --perturb-finding {k}, the 49 others unchanged"
    if k=='01': rep='12 places; README 5 -> 0, configuration 5 -> 0, how-it-works 1 -> 0, dashboard-card 1 -> 0, the others unchanged each time'
    base="The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. " if k not in('01','52','53','54') else ''
    md={'01':'places whose quote, read in context, sends the reader wrong or contradicts its named source','52':'comment units holding a sentence of more than 40 words, a sentence ending at . ! ? or at a blank line, list item or table row','53':'units whose every fact is in the identifiers and literals of the statement beneath','54':'units more than half history whose deletion loses no reason or constraint'}.get(k,MD)
    if k in('02','03','04','05','06','07','09','11','14','34','49'): md+='; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py)'
    sr=(f"Runs and returns {seam[k]} rows for {fv} counted. "+('It lists long units by the same splitter, so it does enumerate its phenomenon under that splitter.' if k=='52' else 'It greps the whole question, not the phenomenon: most rows are candidates to read.' if int(seam[k])>fv+3 else "It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence."))
    V.append(dict(id=x['id'],vote=vote,severity=sev,value=val,metric_definition=md,method=f"V1: the finder's harness and its perturbation re-run on a copy of the tree (load1 1.7, thread_factor 1.00; counts). V2: own harness, own clause and literal per unit. V3: seam_rule run, reach and class read in code.",attacks=base+att,reproduced=rep,independent_value=ind,reachable=reach,**{'class':c+(' (nearest class in bugclasses.json)')},seam_rule_enumerates=sr))
    v=V[-1]; T.append(f"## {x['id']}: {vote}, {sev}\n\n{x['title']}\n\n- **Number:** {val} (finder {fv}). Reproduced: {rep}. Independent: {ind}.\n- **Metric:** {md}.\n- **Attacks:** {v['attacks']}\n- **Reach:** {reach}\n- **Class:** {c}. **Seam rule:** {sr}\n")
json.dump({'unit':'verify-D5-1','votes':V},open(H+'/REPORT.json','w'),indent=1,ensure_ascii=False)
import collections; c=collections.Counter(v['vote'] for v in V)
open(H+'/REPORT.md','w').write(f"""# verify-D5-1: 54 findings of D5-s1

Votes: {dict(c)}. Baseline tree as handed over; 4 cores, counts only, load1 0.5 to 4.2, thread_factor 1.00.

## Harnesses

| file | what it does |
|---|---|
| `v1_perturb.sh` | every finding's perturbation of the finder's harnesses |
| `v2_units.py`, `v2_units.txt` | own clause and refuting literal for 295 of 296 units (the 296th is the whole-file unit of setup.md) |
| `v2_behaviour.py` | 26 production or tool behaviours executed against the text |
| `v2_flow06.py`, `v2_hooks.sh` | the review form and the hooks, run |
| `v2_style.py` | own comment reader and sentence splitter |
| `v3_seams.py` | every seam_rule, run |
| `sample.py` | the 30-row ledger samples, seed 13 |

Own perturbation: `v2_units.py --perturb tests/env_drift.py` takes finding 34 from 17 to 0 and leaves finding 35 at 21.
Leave-one-out: every aggregate is a plain sum of units; dropping any one moves it by one and turns no vote.

## Ledger samples (30 rows each, verdict `true`, seed 13)

| ledger | false or unsupported | miss rate | rows |
|---|---|---|---|
| `LEDGER_M3.tsv` (D5-s1) | 1 of 30 | 3.3 % | M3-30 `README.md#d6772756be` |
| `LEDGER_M4.tsv` (D5-s1) | 1 of 30 | 3.3 % | M4-5 `tools/plan/replan.py#159f67ea20` |

Each row was read beside the code its anchor matches; for long docstrings (M4-9, M4-13, M4-15) I checked the lead claims and not every clause, and the on-page order in M3-29 was taken from its anchor, not from a rendered card. The rates are therefore lower bounds.

Leads, not findings:

- `README.md#d6772756be` says the optimizer "gets steadily better with each one you add". Its only anchor is that a finish-now step exists, which supports nothing about getting better: unsupported.
- `tools/plan/replan.py#159f67ea20` says "each arm names what the old code did instead". The arms' names state the wanted behaviour ("an instrument S plans its class cell: 8 + 1 x 4 = 12 h"): false.
- Product lead beside D5-s1-03: `_command_frequency` and `_write_night_schedule` have no cooling guard.

"""+'\n'.join(T))
print(c)
