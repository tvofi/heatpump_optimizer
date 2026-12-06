import json, os
S = "/root/rv-D13/seat"
ids = ["D13-s1-01", "D13-s3-01", "D13-s3-02", "D13-s3-03"]
files = {"D13-s1-01": "rows_s1.json", "D13-s3-01": "rows_s3_01.json", "D13-s3-02": "rows_s3_02.json", "D13-s3-03": "rows_s3_03.json"}
rows = [json.load(open(f"{S}/{files[i]}")) for i in ids if os.path.exists(f"{S}/{files[i]}")]
rep = {"round": 11, "intake": "schema re-intake 2026-12-06", "kit": "55ace1b088ee1c36741d6c99a19d9d6553722902",
       "main_sha": "c6e70c0b9ca71d907797db0bc0810bc0f5a48e22", "baseline_sha": "92d38ecb640bd462f2e19c0814d0f0b7df1ee692", "rows": rows}
json.dump(rep, open(f"{S}/REPORT.json", "w"), indent=1)
print("rows", [r["id"] for r in rows])
