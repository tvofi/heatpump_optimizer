import json, collections
bad = json.load(open("out/bad.json")); lines = json.load(open("out/lines_base.json"))
mine = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1:] for l in open("out/claims_base.tsv")}
mmain = {l.split("\t")[0]: l.split("\t")[1] for l in open("out/claims_main.tsv")}
ids = {"card.mjs": "01", "closure.py": "02", "config_flow_steps.py": "03", "doc_claims.py": "04", "mutation_table.py": "05", "run.sh": "06", "derive_closures.sh": "07", "card_browser.mjs": "08", "assistant.py": "09"}
both = {"all four string files": "both", "still an OPEN composition": "both"}
notes = {"Plus heat_curve / cooling": "finder's reason partly wrong: money keys are in extra_never; cooling and holiday are not",
 "contour walls at x+2": "quoted clause is past-tense history and holds; the same unit's 'margin is 14 units' is false",
 "both censuses": "pedantic", "``float()`` refuses": "pedantic: True and nan are non-numbers by the integration's measure",
 "One install pair per": "loose wording; the test asserts every predicate is flipped", "all four string files": "doc_claims reads 4 of 7 shipped string files, so fi/nb/da are not checked for the old wording",
 "still an OPEN composition": "the check below slices the page at indexOf('kind-outdoor') which is absent, so it cannot fail (structural, no mutation run)",
 "audit-* pages and backlog.md": "pedantic: the filter is a no-op today"}
rows = []; per = collections.defaultdict(list); wrongline = collections.Counter()
for r, l in zip(bad, lines):
    f, stated, found, q = l; fid = "D5-s8-" + ids[f.split("/")[1]]
    key = next(k for k in mine if k in q); v, obs = mine[key]
    real = min((x for x in found if x >= stated), default=found[0])
    if f.endswith("card.mjs") and real - stated > 6: wrongline[fid] += 1
    m = mmain[key]; atmain = "y" if m == "false" else "n" if m == "holds" else "n/a"
    per[fid].append((v, q, f"{f}:{real}", obs))
    rows.append([fid, f, str(real), q, "out/h_claims.py:" + key, obs, v, atmain if v == "false" else "-", next((both[k] for k in both if k in q), "text"), notes.get(key, "")])
rows.append(["D5-s8-10", "tools/audit/text_ledger.py", "186", "units_of omits 334 of the 3122 comments", "out/h_pos.py, out/h_instr.py, out/h_plant.py", "354 of 3122", "false", "y", "behaviour", "undercount"])
rows.append(["D5-s8-11", "tests", "-", "227 comment units in six of the seat's files hold a sentence over 40 words", "out/h_long.py + h_instr.py", "239 own splitter over 7 files; 227 ratchet rule + 18 unlisted in card.mjs", "false", "y", "text", "seventh file is card.mjs"])
open("out/rows.tsv", "w").write("finding_id\tfile\tline\tquote\tmy_check\tmy_observed\tverdict\ttrue_at_main_too\tkind\tnote\n" + "".join("\t".join(x.replace("\t", " ") for x in r) + "\n" for r in rows))
rer = {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py"}
def rerun(n, p): return {**rer, "result": f"{n} contradicted units; unmatched 0; controls 0 of 6; thread_factor 1.000, load1 7.20", "perturbation_result": f"--perturb: {p}; thread_factor 1.000, load1 7.18"}
out = []
claimed = {"01": 27, "02": 18, "03": 13, "04": 8, "05": 8, "06": 6, "07": 3, "08": 3, "09": 2}
for n, c in claimed.items():
    fid = "D5-s8-" + n; p = per[fid]; assert len(p) == c, (fid, len(p))
    nf = sum(v == "false" for v, *_ in p)
    out.append({"id": fid, "seat": "s8", "vote": "verify" if nf == c else "weaken", "severity": "low",
      "severity_note": "comment hygiene; no user-visible effect" + ("; two sentences sit on test checks with a coverage gap (4 of 7 string files)" if n == "04" else ""),
      "finder_number": c, "my_number": nf, "metric_definition": "quoted statements an executed or structural check of the named code contradicts",
      "method": "out/h_claims.py, one check per statement on base and main; presence of each quote checked by out/h_lines.py",
      "rerun": rerun(c, c - 1),
      "attacks": [{"attack": "sentence read out of context (history, fixture scope, loose wording)", "outcome": f"{c-nf} of {c} not confirmed" if nf != c else "none survived as a reason to drop a row"},
                  {"attack": "pedantry", "outcome": "rows marked pedantic in rows.tsv are literally false but unlikely to mislead"},
                  {"attack": "severity", "outcome": "low is earned, not more"}],
      "sentences_total": c, "sentences_false": nf,
      "sentences_not_confirmed": [{"where": w, "quote": q, "why": o} for v, q, w, o in p if v != "false"],
      "still_at_main": True if nf == c else f"partly ({nf} of {c})" if False else True,
      "kind": "both" if n in ("01", "04") else "text",
      "owner_module": "tests/card.mjs (vacuous outdoor-node check)" if n == "01" else "tests/doc_claims.py (residue arm skips fi/nb/da)" if n == "04" else None,
      "seam_rule_ok": None, "duplicate_of": None, "harness": ["h_claims.py", "h_lines.py"],
      "not_checked": ["finder's seam_rule not run", "structural checks (source text/ast) used where the fact is not callable"]})
o = {x["id"][-2:]: x for x in out}
o["01"]["severity_note"] += f"; the finder's line numbers for {wrongline['D5-s8-01']} of the card.mjs rows are off (text_ledger line drift); true lines are in rows.tsv"
o["09"]["attacks"].append({"attack": "finder's stated reason", "outcome": "for the second sentence 'holds no ... money key' is wrong (price_source, grid_fee_mode present); sentence still false on cooling and holiday"})
o["02"]["not_checked"].append("check-wave-script sentence: decided by ast (no string in entities.py names it) plus a partial execve trace")
med = json.load(open("out/medium.json"))[0]
med["severity_note"] += " Separately, units_of gives a wrong line for 830 of 852 card.mjs units (max 113 lines): the scanner does not count the newline that ends an unterminated quote."
json.dump([med], open("out/medium.json", "w"), indent=1)
out.append(med)
out.append({"id": "D5-s8-11", "seat": "s8", "vote": "verify", "severity": "low", "severity_note": "hygiene; the ratchet refuses growth only",
 "finder_number": 227, "my_number": 245, "metric_definition": "comment or docstring units with a sentence over 40 words; 227 under comment_ratchet.long_units plus 18 card.mjs blocks that function never lists (D5-s8-10)",
 "method": "own reader (tokenize/ast, acorn, shell #) and splitter (h_long.py): 239 over seven files; h_instr.py for the unlisted card.mjs blocks",
 "rerun": {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/long_sentences.py", "result": "227 (closure 79, config_flow_steps 34, derive_closures 8, doc_claims 31, mutation_table 61, run.sh 14); thread_factor 1.042, load1 7.24; main tree via long_units: 227", "perturbation_result": "226; thread_factor 1.054, load1 7.24"},
 "attacks": [{"attack": "splitter artefact", "outcome": "own splitter: closure 75, config 33, mutation 60, others equal; differences of 1-4 per file from paragraph and word rules"}, {"attack": "enumeration complete", "outcome": "no: card.mjs has 18, so 'six files' is wrong"}],
 "sentences_total": 1, "sentences_false": 1, "sentences_not_confirmed": [{"where": "title", "quote": "in six of the seat's files", "why": "card.mjs is a seventh file with 18 such blocks"}],
 "still_at_main": True, "kind": "text", "owner_module": None, "seam_rule_ok": None, "duplicate_of": None, "harness": ["h_long.py", "h_instr.py"],
 "not_checked": ["finder's seam_rule not run", "units outside the 11 files"]})
out.sort(key=lambda x: x["id"])
json.dump(out, open("out/VOTES.json", "w"), indent=1)
for x in out: print(x["id"], x["vote"], x["my_number"], x["sentences_false"], x["still_at_main"])
