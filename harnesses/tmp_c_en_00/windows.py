import sys; sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import dhw_schedule as d
ex=['06:00-08:30, 17:00-22:00','weekdays 06:00-08:30, weekend 08:00-09:30','Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30']
for s in ex: print(repr(s), 'valid=',d.is_valid_spec(s))
print('noselector weekly=',d.parse_weekly_windows('06:00-08:30'), 'parse_windows=',d.parse_windows('06:00-08:30'))
w=d.parse_weekly_windows('Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30'); print(w)
# precedence
fb=[(6.0,8.5)]; hol=[(9.0,10.0)]; ov=[[(1.0,2.0)],None,None,None,None,None,None]
print('prec mon (override,holiday on)=',d.windows_for_day(None,0,fb,hol,True,ov),' tue holiday=',d.windows_for_day(None,1,fb,hol,True,ov),' tue normal=',d.windows_for_day(None,1,fb,hol,False,ov))
print('minwin',d.MIN_WINDOW_MINUTES)
for bad in ['06:70-08:00','25:00-26:00','weekdays','06:00','06:00-06:00','ab:cd-08:00','24:30-01:00']:
    try: d.parse_windows(bad); d.parse_weekly_windows(bad); print(bad,'accepted')
    except Exception as e: print(bad, type(e).__name__, getattr(e,'translation_key',None), getattr(e,'placeholders',None) or e.args)
