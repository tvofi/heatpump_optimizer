import sys
sys.path[:0]=["tests/hastub","custom_components"]
from heatpump_optimizer import comfort_band as b
base={"day_start_hour":7,"day_end_hour":22,"comfort_temp_day":21,"comfort_temp_night":19,"min_temp":18,"max_temp":23,"target_temp":21}
for name,st in {"ordinary":{},"day end 0":{"day_end_hour":0},"start and end 0":{"day_start_hour":0,"day_end_hour":0},"comfort 14":{"comfort_temp_day":14}}.items():
    stored={**base,**st}; al={(v.field,v.code) for v in b.violations({},stored)}
    for up in ({"day_start_hour":5},{"day_end_hour":20},{"day_end_hour":24},{"dhw_min_temp":44},{"comfort_temp_day":19.5,"target_temp":19.5}):
        print(name,"| stored problems",sorted(al),"| save",up,"->",[(v.field,v.code) for v in b.violations(up,stored) if (v.field,v.code) not in al] or "taken")
