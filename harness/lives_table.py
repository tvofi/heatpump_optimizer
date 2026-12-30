"""The lives' JSON lines as a table; money per day over the counted days, end heat counted (net)."""
import json,glob,os,sys
D=float(os.environ.get('DAYS','4')); R={}
for f in glob.glob(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/out/lives*/*.json'):
    try: j=json.load(open(f)); R[(j['house'],int(j['day']),j['seed'],['v1120','v1135','main','head'].index(j['tree']))]=j
    except Exception: pass
print('| house | out C | seed | tree | net a day | kWh a day | K.h tap under 45 | K.h under 20 C day | night under 19.5 | rooms C | warmest store | starts | end heat kWh |\n|'+'---|'*13)
for k in sorted(R): j=R[k]; print(f"| {k[0]} | {k[1]} | {k[2]} | {j['tree']} | {j['net']/D:.2f} | {j['kwh']/D:.1f} | {j['tap_kh']:.2f} | {j['day_under20_kh']} | {j['night_under195_kh']} | {j['room_min']}-{j['room_max']}, mean {j['room_mean']} | {j['store_max']} of {j['limit']:.0f} | {j['starts']:.0f} | {j['left']} |")
