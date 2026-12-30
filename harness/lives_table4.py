"""Lives as a table (from lives_table.py). Head and main of this reading; main at -10 and 7 C comes from the brc3 review's files (out/lives of 1beb83b3f7; main's product code is the same commit range, a5b4956115)."""
import json,glob,os,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); old=sys.argv[1]; R={}
for d,who in ((H+'/out/lives','now'),(H+'/out/lives_b','now'),(H+'/out/lives_restart','restart 12:00 daily'),(H+'/out/lives_restart8','restart 04:00 and 18:00 daily'),(H+'/out/lives_restart_top','restart 04:00 and 18:00, lower seeded from the top'),(H+'/out/lives_top_always','lower part read from the top probe every cycle'),(old,'brc3 review')):
    for f in sorted(glob.glob(d+'/*.json')):
        try: j=json.load(open(f))
        except Exception: continue
        if j['house'] not in('field-uniform','field-tank') or j['seed']!=1 or j['tree'] not in('head','main'): continue
        t={'brc3 review':'22fe976d3a' if j['tree']=='head' else 'main'}.get(who,j['tree']+('' if who=='now' else ', '+who)); R[(j['house'],int(j['day']),t)]=j
print('| house | out C | tree | net a day | kWh a day | K.h tap under 45 | K.h under 20 day / 19.5 night | rooms C | warmest store | starts | cut kWh | diverted kWh | over 23 C K.h |\n|'+'---|'*13)
for k in sorted(R): j=R[k]; print(f"| {k[0]} | {k[1]} | {k[2]} | {j['net']/4:.2f} | {j['kwh']/4:.1f} | {j['tap_kh']:.2f} | {j['day_under20_kh']} / {j['night_under195_kh']} | {j['room_min']}-{j['room_max']}, mean {j['room_mean']} | {j['store_max']} | {j['starts']:.0f} | {j['cut']:.1f} | {j['diverted']:.1f} | {j['over_kh']:.2f} |")
