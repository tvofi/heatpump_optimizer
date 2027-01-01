"""Builds REPORT.json and REPORT.md from FINDINGS.json, indep.json and the judgements below."""
import json,os
from pathlib import Path
W=Path.home()/"verify-D5-5"; F=json.load(open(Path.home()/"FINDINGS.json")); I=json.load(open(W/"indep.json"))
MD="comment or docstring units of the file whose WHOLE sentence, read with its own block, is contradicted by running the code it describes (or by its syntax tree / parsed file where running needs GitHub)"
FD="finder's: units whose quoted fragment stands in the unit and whose predicate is true"
EXTRA={
"D5-s5-01":"Three of the 28 do not stand. #ee6dacc619: None does make that push's check-runs listing answer HTTP 502, so 'None an unreadable listing' holds. #4a66d9008f: both steps the sentence names run, in that order; the unnamed third (pause_resume) is an omission. #840a7a40ed: the ranks it names hold for the entries its checks use, and the P420 comment 13 lines down adds the rest. Weak but standing: #7e2000a3d2 (the next sentence of the same docstring states the truth), #b498d526ed (only a remote-tracking ref moves). The ones a developer could act on wrongly: #3f116ef484 (culprit: ONE closure suffices, executed), #ff121620ef (cache key omits the undefined-name check's inputs), #4f55010e8f (any approval passes, not the newest, executed), #ec1208307b (raises, not None). Same fault as D5-s5-36 in #9ba4a78a6c ('the one reader' of job logs).",
"D5-s5-05":"#5760c14897 is the weakest: the comment two lines below it states the exception. #6ac97ca85b is contradicted by a comment inside the same function as well as by the code.",
"D5-s5-06":"Production file, comment only: no house behaves differently. #b04afbe40d is false only when some price is negative and larger in size than the dearest (5.0 against 1.0 at prices 0.1/-0.5); with no negative price the sentence is exact.",
"D5-s5-09":"#1ef1aa0788 can be read as 'Beat.env's PATH is not reproduced'; the returned dict still carries PATH, and a caller reads it back. #e9438e44df: 2 of 12 CASES have no null control.",
"D5-s5-12":"One of the two does not stand. #64a98be34a says scopes.json's owner_only is the one declaration every caller reads; paired_dims reads that same declaration (it only skips the helper), so nothing is contradicted. #09f308791f stands: the flag's literal appears once, in add_argument.",
"D5-s5-15":"#55c706560a is the weaker: 'two countermeasures' has no marked referent, but no reading gives two of cm_kind (3 groups). #0f3346df15 is plain: 3 commits.",
"D5-s5-17":"The harness cannot load (rc 1, AttributeError); putting the symbol back loads it. It is a committed record nothing in the gate runs, so the cost is to whoever re-runs it.",
"D5-s5-21":"REFUTE. The finder cut the sentence: it reads 'minutes of jobs that never started BEFORE THAT MOMENT (queue slots a cancel frees)'. Executed on a planted run whose one job started 10 min after the newer head and ran 15 min: runner_min_after_newer_head = 15, so those minutes are counted, as the sentence says. The separate job count is an additional output, not a contradiction.",
"D5-s5-26":"A usage synopsis that omits one accepted role; the enqueue line of the same docstring lists it. An incomplete list, low even among these.",
"D5-s5-25":"When the rule was active, which is the ordinary case, 'active' is what is written back. The sentence is false when it was disabled or in evaluate mode.",
"D5-s5-36":"The script's own reads do go through the one reader; the sentence is false of the tree (replay_draws.py reads the endpoint itself). Same fault as D5-s5-01's #9ba4a78a6c.",
"D5-s5-14":"#bbca103501 executed: a draft and an unsettled pull request, merge state CLEAN, both print MERGE-READY; the BLOCKED and BEHIND controls print none. Whether GitHub reports CLEAN for a draft was not measured.",
"D5-s5-35":"The sentence names a refusal that was retired: a seat would write a row nobody requires.",
}
votes=[]
for x in F:
    i,f=x["id"],x["files"][0]; u=I[f]; n=sum(r[1] is True for r in u); v0=x["evidence"]["value"]; assert len(u)==v0 and not any(r[1] is None for r in u)
    vote="refute" if n==0 else "weaken" if n<v0 else "verify"
    prod=f.startswith("custom_components")
    att=(f"Household: nothing goes wrong; {'the file ships but the units are comments' if prod else 'the file is a developer tool or audit harness that Home Assistant never loads'}. Developer: a reader is told something the code does not do. "
      +EXTRA.get(i,"Read whole with its neighbours, no wording makes the sentence true. ")
      +" Perturbation: moves to 0, but claims.py --perturb deletes the quote before testing for it, so it must give 0 and does not test the predicate"+("; harness_imports.py --perturb (symbol restored) is a real one: load failures 1 -> 0." if i=="D5-s5-17" else ".")
      +" Null control: the finder's harness has none; mine returns HOLDS for 5 of the unit's 91 units, and 28 of 30 sampled 'true' rows hold. Leave-one-out: "+(f"dropping any one unit leaves {n-1} of {n}, no unit carries the finding." if n>1 else "one unit, nothing to drop.")+" Counts are contention-immune.")
    votes.append(dict(id=i,vote=vote,severity="low",value=n,metric_definition=MD+"; "+FD,
      method="V1: claims.py --only "+f+", --perturb, plus the whole-table run. V2: indep.py (own predicates; each unit's full sentence read beside its code). Observations: "+" | ".join(f"#{r[0]} {'contradicted' if r[1] else 'holds'}: {r[2][:260]}" for r in u),
      attacks=att,reproduced=f"{v0} (finder's value {v0}, tolerance 0; perturbed 0; load1 3.35, thread_factor 1.00)",independent_value=f"{n} of {v0} (load1 1.09, thread_factor 1.00)",
      reachable=("yes as source text: the module is imported in real Home Assistant, but a comment has no runtime effect; no stub symbol is involved" if prod else "not in Home Assistant: developer tooling outside the shipped package; reached by a seat or developer who reads or runs the file; no stub symbol is involved"),
      **{"class":"N-move-stale-path (an executable consumer resolves a symbol at its old home); nearest existing I5" if i=="D5-s5-17" else "none: the sentence holds (I5 had it been false)" if n==0 else "I5"},
      seam_rule_enumerates=f"no: it prints the {v0} hand-listed unit(s) of claims_table.py for this file, not every unit of the file; a further false sentence would not appear"))
json.dump({"unit":"verify-D5-5","votes":votes},open(W/"REPORT.json","w"),indent=1)
from collections import Counter
c=Counter(v["vote"] for v in votes); tot=sum(v["value"] for v in votes)
L=["# verify-D5-5",f"\nVotes: {dict(c)}. Units: finder 91, mine {tot}. All severities low.",
"\nMachine: 4 CPU Linux container. Commands: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 $HOME/verify-D5-5/indep.py` from the tree's root; logs v1_plain.log, v1_pert.log, v1_hi.log, seam_only.log, indep.log.",
"\n## Limits that bear on every finding\n\n- The finder's `--perturb` removes the quoted text and then asks whether the text is there. It moves in the stated direction, so no finding is void by the contract, but it proves nothing about the code.\n- Most of the finder's predicates look for a source string; they have no null control.\n- Evidence passages were gathered by read-only helper agents; every judgement and measurement is the seat's.\n- Of my own checks, some execute the code and others read its syntax tree or text. For #7bfe6e790a, #1901cfe3c6, #5760c14897, #6ac97ca85b, #89851b6ad8, #bf0aeda515, #25feab4313, #ff121620ef, #ba56e7a7ba, #fe7af16723 the deciding code was read, not run. indep.py's check of #89851b6ad8 is a placeholder: that vote rests on reading `s2` (returns 1 on a failed fetch) and `scan` (returns that rc, and a later run starts a new pass).",
"\n## Ledger sample (30 `true` rows of D5/s5/LEDGER.tsv, seed 13)\n\nMiss rate: 2 of 30 (6.7 %). The ledger holds 3695 true, 435 no-claim, 91 false, 51 unverifiable rows. Rows and code: sample.txt; executed checks: sample_checks.log.\n\nLeads, not findings:\n\n- `tools/audit/seat/owed_watch.py#a383b87d23` (line 59): the stamp is 'led by nothing, `FIRED ` or `- FIRED `'; FIRED_STAMP also matches `- 2026-01-01T10:00Z`.\n- `tools/audit/seat/ci_priority.py#4afe1502ad` (line 57): 'SettingError naming the key that refused it'; a setting that is no object raises 'setting is not an object', which names no key.\n\nThe other 28 rows:\n"]
L+=[l.replace("##### ","- ").rstrip() for l in open(W/"sample.txt") if l.startswith("##### ")]
L.append("\n## Findings")
for v in votes: L.append(f"\n### {v['id']} -- {v['vote']}, {v['severity']}\n\n- number: {v['independent_value']}; reproduced {v['reproduced']}\n- method: {v['method']}\n- attacks: {v['attacks']}\n- reachable: {v['reachable']}\n- class: {v['class']}; seam rule enumerates: {v['seam_rule_enumerates']}\n- metric: {v['metric_definition']}")
(W/"REPORT.md").write_text("\n".join(L).replace("The other 28 rows:","All 30 rows drawn (rows 2 and 7 are the two above):")+"\n"); print(c,tot)
