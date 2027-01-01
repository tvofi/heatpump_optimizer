"""Write ledger_m4.tsv and ledger_m3.tsv from checks/*.jsonl and results/*.jsonl (run run_checks.py first)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent
B = "dev/audit/rounds/round13/D5/s3/run_checks.py"
c = lambda s: " ".join(str(s).split())
for step, pre in (("m4", "s"), ("m3", "m3_")):
    out = ["unit\tline\tkind\tcommand\tresult\tverdict\ttruth"]
    for p in sorted((H / "checks").glob(pre + "*.jsonl")):
        st = {}
        for l in (H / "results" / p.name).read_text().splitlines():
            o = json.loads(l); st[o["unit"]] = o["state"]
        for l in p.read_text().splitlines():
            r = json.loads(l)
            if r["kind"] == "no-claim": out.append("\t".join([r["unit"], str(r["line"]), "no-claim", "", "", "-", ""])); continue
            s = st.get(r["unit"], "read; no executed check settles it")
            out.append("\t".join([r["unit"], str(r["line"]), "claim", f"{B} {p.stem}", c(s), r["verdict"], c(r["truth"])]))
    (H / f"ledger_{step}.tsv").write_text("\n".join(out) + "\n")
