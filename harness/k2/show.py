import json,sys
for l in open(sys.argv[1]):
    r=json.loads(l); print(r["arm"],r["price"],"R",r["R"],"off",r["offset"],"sek_arm %.3f cont %.3f total %.3f kwh %.2f"%(r["sek_arm"],r["sek_cont"],r["sek_total"],r["kwh_arm"]),
      "def",round(r["z1_arm"]["def_Kh"]+r["z2_arm"]["def_Kh"]+((r["z1_cont"] or {}).get("def_Kh",0))+((r["z2_cont"] or {}).get("def_Kh",0)),4),"belowT arm %.2f cont %.2f"%(r["z1_arm"]["below_target_Kh"]+r["z2_arm"]["below_target_Kh"],(r["z1_cont"] or {}).get("below_target_Kh",0)+(r["z2_cont"] or {}).get("below_target_Kh",0)),
      {k[:3]:round(v,2) for k,v in r["end_arm"].items()}, r["starts_arm"], round(r["load1"],2))
