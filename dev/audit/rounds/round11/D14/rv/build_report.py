import json, glob, os
seat = os.path.expanduser("~/rv-D14/seat")
rows = [json.load(open(p)) for p in sorted(glob.glob(f"{seat}/rows/*.json"))]
rep = {"round": 11, "intake": "schema re-intake 2026-12-06", "kit": "55ace1b088ee1c36741d6c99a19d9d6553722902",
       "main_sha": "c6e70c0b9ca71d907797db0bc0810bc0f5a48e22", "baseline_sha": "92d38ecb640bd462f2e19c0814d0f0b7df1ee692",
       "rows": rows}
json.dump(rep, open(f"{seat}/REPORT.json", "w"), indent=1)
print("rows", [r["id"] for r in rows])
