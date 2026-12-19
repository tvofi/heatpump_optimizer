import json, collections, subprocess
SP = "/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad"
C5 = f"python3 {SP}/tmp-c2/c5count.py"
units = {l.split("\t")[0]: l.split("\t") for l in open(f"{SP}/chunks/c2_units.tsv")}
led = [l.rstrip("\n").split("\t") for l in open(f"{SP}/out/c2_ledger.tsv")]
byfile = collections.defaultdict(list)
for uid, v, note in led:
    if v != "ok": byfile[uid.split("#")[0]].append((uid, v, note))
pert = {}
for l in open(f"{SP}/tmp-c2/pertdiff.txt"):
    f, d = l.rstrip("\n").split("|", 1); pert[f] = d[2:].strip()
c5counts = {}
for f in byfile:
    c5counts[f] = int(subprocess.run(C5.split() + [f], capture_output=True, text=True, cwd=f"{SP}/wt").stdout.split()[-1])
after = {"custom_components/heatpump_optimizer/grid_fee.py":0,"custom_components/heatpump_optimizer/heat_curve.py":3,"custom_components/heatpump_optimizer/heat_energy.py":5,"custom_components/heatpump_optimizer/inputs.py":9,"tools/audit/carry_audit.py":13,"tools/audit/check_scopes.py":16,"tools/audit/enumerate.py":2,"tools/audit/fold_ledger.py":6,"tools/audit/judge_batch.py":3,"tools/audit/leak_detectors.py":1,"tools/audit/machinery_ratchet.py":2,"tools/audit/merge_fastpath.py":0,"tools/audit/merge_throughput.py":12,"tools/audit/prepare_baseline.sh":5,"tools/audit/prose_counts_census.py":1,"tools/audit/regret_oracle.py":1,"tools/audit/seat/plan_audit.py":5,"tools/audit/seat/plan_page.py":4,"tools/audit/seat/plan_phases.py":2,"tools/audit/seat/plan_public.py":0,"tools/audit/seat/plan_table.py":1,"tools/audit/seat/plant_recall.py":1,"tools/audit/seat/policy_reread_check.py":0,"tools/audit/seat/postmerge.py":5,"tools/audit/seat/pr_args.sh":44}
special = {
"custom_components/heatpump_optimizer/inputs.py": dict(
  claim="C1: the docstring of InputHealth.problem_entity_ids (inputs.py#9eb7252b86, line 228) says it holds 'The same readings :meth:`details` reports', but details() skips a quiet reading (`or reading.quiet`, line 209) while problem_entity_ids keeps every reading that is not ok; a pushed pump flag past its limit (_age_gate sets problem='stale' and quiet=True, lines 1223-1226) is therefore published in `problem_inputs` (coordinator.py:5469) and missing from `input_problems`. Also C5: {c5n} sentence(s) over 40 words in {c5u} unit(s).",
  harness="PYTHONPATH=tests/hastub python3 -c \"from custom_components.heatpump_optimizer.inputs import InputHealth as H, InputReading as R; h=H(); h.record(R('k','sensor.x',value=1.0,problem='stale',quiet=True)); print(len(set(h.problem_entity_ids)-{d['entity_id'] for d in h.details()}))\"",
  metric="entity ids problem_entity_ids returns that details() does not report, for one quiet stale reading (the docstring says 0)",
  perturbation="in a temp copy of custom_components/ (tmp-c2/pkgA), problem_entity_ids filters `and not reading.quiet` like details(): before 1, after 0 (harness run from the copy with PYTHONPATH=<wt>/tests/hastub)",
  null_control="same harness with quiet=False (an ordinary stale reading, which both lists hold): 0",
  severity="low", fix="say which readings it adds over details() (quiet pushed flags), or filter quiet readings so the two agree; split the >40-word sentences", criterion="C1;C5", cls="bug"),
"custom_components/heatpump_optimizer/heat_price.py": dict(
  claim="C1: the module docstring (heat_price.py#467c5d1e13, lines 11-16) says hot water drawn on a step moves no COP and 'Hot water keeps the bare ``dhw_cop``', but dhw_heat_cops (line 108) multiplies dhw_cop by partload_at at the step's dhw_power_schedule, and coordinator.py:4938 publishes the hot-water heat price through dhw_heat_cops with thermal_model.partload_factor; with cop_partload_derate > 0 the published hot-water COP is not the bare dhw_cop.",
  harness="PYTHONPATH=tests/hastub python3 -c \"from types import SimpleNamespace as S; from custom_components.heatpump_optimizer import heat_price as hp; from custom_components.heatpump_optimizer.thermal_model import ThermalParameters as P, partload_factor as f; p=P(cop_partload_derate=0.2); r=S(dhw_cop=[3.0,3.0],dhw_power_schedule=[p.max_electrical_power,p.min_electrical_power]); print(sum(a!=b for a,b in zip(hp.dhw_heat_cops(r,p,f),r.dhw_cop)))\"",
  metric="steps whose published hot-water COP differs from the bare dhw_cop (docstring says 0)",
  perturbation="temp copy of custom_components/ (tmp-c2/pkgB) with dhw_heat_cops returning list(result.dhw_cop), i.e. the code the docstring describes: before 1, after 0",
  null_control="same harness with cop_partload_derate=0.0: 0",
  severity="low", fix="rewrite the docstring's hot-water sentence: the hot-water heat price is dhw_cop times partload_at at the step's hot-water draw (dhw_heat_cops)", criterion="C1", cls="bug"),
"tools/audit/seat/plan_table.py": dict(
  claim="C2: the self-test comment plan_table.py#edc3e23673 (line 214) defines the wave math as 'gen_table_rev3.py's recurrence'; no tracked path is gen_table_rev3.py (the recurrence lives in roster_lib.depth_of). Also C5: {c5n} sentence(s) over 40 words in {c5u} unit(s).",
  harness="f=${F:-tools/audit/seat/plan_table.py}; n=$(grep -c 'gen_table_rev3\\.py' \"$f\"); m=$(git ls-files '*gen_table_rev3*' | wc -l); echo $(( m == 0 ? n : 0 ))",
  metric="lines naming gen_table_rev3.py while no tracked path holds it",
  perturbation="F=<copy> with 'gen_table_rev3.py's recurrence' -> 'roster_lib.depth_of recurrence': before 1, after 0",
  null_control="same shape for roster_lib.py, which is tracked: 0",
  severity="low", fix="name roster_lib.depth_of instead of the untracked script; split the long docstring sentences", criterion="C2;C5", cls="hygiene"),
"tools/audit/prepare_baseline.sh": dict(
  claim="C2: prepare_baseline.sh#e661a0cc0a (line 198) says 'tests/entities.py:12140 reads it with Path(...).read_text() at import'; line 12140 is unrelated (_ss_findings), the RELEASE_NOTES.md read is at line 26141. C1: prepare_baseline.sh#32bf6e10c0 (line 240) says ISOLATED_DIMS is 'One list, read three times below'; $ISOLATED_DIMS is read four times (lines 254, 295, 301, 309). Also C5: {c5n} sentence(s) over 40 words in {c5u} unit(s).",
  harness="f=${F:-tools/audit/prepare_baseline.sh}; n=$(grep -o 'entities.py:[0-9]*' \"$f\" | cut -d: -f2); a=$(sed -n \"${n}p\" tests/entities.py | grep -c RELEASE_NOTES); u=$(awk '/^ISOLATED_DIMS=/{s=1;next} s && /[$]ISOLATED_DIMS/' \"$f\" | wc -l); c=$(grep -c 'One list, read three times' \"$f\"); echo $(( (1-a) + (c>0 && u!=3 ? 1 : 0) ))",
  metric="units contradicted by the code they cite: the cited entities.py line not reading RELEASE_NOTES, plus a stated read count that differs from the reads",
  perturbation="F=<copy> with ':12140' -> ':26141': before 2, after 1; F=<copy> with 'read three times' -> 'read four times': before 2, after 1",
  null_control="both edits together read 0 (each arm moves alone, so neither is the other's artefact)",
  severity="low", fix="cite the check by name (the RELEASE_NOTES heading check) rather than a line number, and say four reads (or drop the count)", criterion="C1;C2;C5", cls="hygiene"),
"tools/audit/machinery_ratchet.py": dict(
  claim="C1: the self-test comment machinery_ratchet.py#9ede06e053 (line 589) says 'a machinery merge, so the base reads 3 of 4', but the caps written just above set w=5 and the check on the next line, which passes, reads 'the base window reads 3 nonproduction of 5'. Also C5: {c5n} sentence(s) over 40 words in {c5u} unit(s).",
  harness="c=$(grep -c 'so the base reads 3 of 4' \"${F:-tools/audit/machinery_ratchet.py}\"); s=$(python3 -I tools/audit/machinery_ratchet.py --self-test | grep -c 'ok   the base window reads 3 nonproduction of 5'); echo $((c*s))",
  metric="the comment's '3 of 4' present while the executed self-test passes '3 nonproduction of 5'",
  perturbation="F=<copy> with '3 of 4' -> '3 of 5': before 1, after 0",
  null_control="the window the comment implies (4) is read by no passing check: the same harness grepping 'reads 3 nonproduction of 4' prints 0",
  severity="low", fix="say '3 of 5' (the window is five merges); split the long docstring sentences", criterion="C1;C5", cls="hygiene"),
}
out = []; k = 0
for f in sorted(byfile):
    k += 1
    fails = byfile[f]
    ev = [f"{f}:{units[u][1]} ({u.split('#')[1]}, {v[5:]})" for u, v, _ in fails]
    c5u = [u for u, v, _ in fails if "C5" in v]
    c5n = c5counts[f]
    if f in special:
        s = dict(special[f]); claim = s["claim"].format(c5n=c5n, c5u=len(c5u))
        if c5u: claim += " C5 units: " + ", ".join(u.split("#")[1] for u in c5u) + f" (count: {C5} {f} -> {c5n})."
        rec = dict(id=f"D5-k3-c2-{k}", dimension="D5", claim=claim, evidence=ev, harness=s["harness"], metric=s["metric"],
                   perturbation=s["perturbation"], null_control=s["null_control"], severity=s["severity"], owning_seam=f,
                   fix=s["fix"], criterion=s["criterion"], **{"class": s["cls"]})
    else:
        extra = ""
        if f == "tools/audit/carry_audit.py":
            extra = " and carry_audit.py#2565f8c976 (owner_corpus, line 972) ends '(the sweep's own.py)', a term neither the function nor the module defines"
        claim = (f"C5: {c5n} sentence(s) over 40 words in {len(c5u)} comment/docstring unit(s) of {f}{extra}. Units: "
                 + "; ".join(f"{u.split('#')[1]} (L{units[u][1]}: {n})" for u, v, n in fails) + ".")
        pd = pert.get(f, "")
        rec = dict(id=f"D5-k3-c2-{k}", dimension="D5", claim=claim, evidence=ev,
                   harness=f"{C5} {f}", metric="sentences of the file's D5 units (text_ledger units_of) over 40 words, usage lines excluded",
                   perturbation=f"a copy with one >40-word sentence split in two (first changed line: {pd!r}), read as `{C5} <copy> {f}`: before {c5n}, after {after[f]}",
                   null_control=f"{C5} tools/audit/repo_root.py -> 0 (short units); {C5} custom_components/heatpump_optimizer/frontend.py -> 0",
                   severity="low", owning_seam=f, fix="split each listed sentence at its clause boundaries (<= 40 words each)" + ("; define or drop 'the sweep's own.py'" if extra else ""),
                   criterion="C5", **{"class": "hygiene"})
    out.append(rec)
with open(f"{SP}/out/c2_findings.jsonl", "w") as fh:
    for r in out: fh.write(json.dumps(r) + "\n")
print(len(out))
