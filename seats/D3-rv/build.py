import json, pathlib
S = pathlib.Path(__file__).parent
IDS = ["D3-s1-52"] + ["D3-s1-%d" % i for i in range(62, 72)]
rows = []
for i in IDS:
    p = S / "rows" / f"{i}.json"
    rows.append(json.loads(p.read_text()) if p.exists() else {"id": i, "vote": "pending"})
rep = {"round": 11, "intake": "schema re-intake 2026-12-06", "kit": "fc1a7092b873bd5989509e0957240842e32361df",
       "main_sha": "c6e70c0b9ca71d907797db0bc0810bc0f5a48e22", "baseline_sha": "92d38ecb640bd462f2e19c0814d0f0b7df1ee692",
       "rows": rows}
(S / "REPORT.json").write_text(json.dumps(rep, indent=1) + "\n")
print("rows with vote:", sum(1 for r in rows if r.get("vote") not in (None, "pending")))
