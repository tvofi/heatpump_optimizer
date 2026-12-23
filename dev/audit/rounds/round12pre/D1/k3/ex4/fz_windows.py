import random, sys, string, collections
sys.path.insert(0,'tests')
from heatpump_optimizer.dhw_schedule import parse_windows, parse_weekly_windows, DHWWindowError
from heatpump_optimizer import tariff
rnd = random.Random(4)
seeds = ["06:00-07:00", "Mo-Fr 06:00-07:00, Sa,Su 08:00-09:30", "22-06", "06:00-07:00;18:00-19:00", "Jan-Mar", "11-3", "dec,jan"]
alpha = "0123456789:-,; MoTuWeThFrSaSuJanFebDec.+eE\t\nxnaif" + "\u0660\u00b2٣"
out = collections.Counter(); ex = {}
def tryf(name, f, s):
    try: f(s)
    except DHWWindowError: out[(name,'DHWWindowError')]+=1
    except Exception as e:
        k=(name,type(e).__name__); out[k]+=1; ex.setdefault(k, (s, str(e)[:80]))
    else: out[(name,'ok')]+=1
cands = []
for i in range(6000):
    s = list(rnd.choice(seeds))
    for _ in range(rnd.randint(1,4)):
        op = rnd.random(); pos = rnd.randrange(len(s)+1)
        if op<0.4: s.insert(pos, rnd.choice(alpha))
        elif op<0.7 and s: s.pop(min(pos,len(s)-1))
        elif s: s[min(pos,len(s)-1)] = rnd.choice(alpha)
    cands.append("".join(s))
cands += ["99999999999:00-1:00", "06:00-07:00"*5000, "\x00", "6:60-7:00", "24:00-24:00", "-", ",", "Mo-", "Mo-Su", "１２:00-13:00", "1e9-2", "nan-inf", "²:00-3:00"]
for s in cands:
    tryf('flat', parse_windows, s); tryf('weekly', parse_weekly_windows, s)
    tariff.peak_tariff_months.cache_clear(); tariff.peak_tariff_hours.cache_clear()
    tryf('months', tariff.peak_tariff_months, s); tryf('hours', tariff.peak_tariff_hours, s)
for k,v in sorted(out.items()): print(k,v)
for k,v in ex.items(): print(k, repr(v)[:160])
for nonstr in [None, 5, 3.5, ["06:00-07:00"], {"a":1}]:
    for name,f in [('flat',parse_windows),('weekly',parse_weekly_windows)]:
        try: f(nonstr); print(name, repr(nonstr), 'ok')
        except Exception as e: print(name, repr(nonstr), type(e).__name__)
