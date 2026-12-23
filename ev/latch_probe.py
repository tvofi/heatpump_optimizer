import os,sys
from types import SimpleNamespace as NS
sys.path[:0]=[os.path.join(os.getcwd(),"tests"),os.path.join(os.getcwd(),"custom_components")]
import harness
from heatpump_optimizer import log_latch as L
class H:pass
class E:
    options={}
    def __init__(s,i,d): s.entry_id,s.data,s.runtime_data=i,d,object()
def run(da,db,key):
    h=H();a,b=E("aaa",da),E("bbb",db);h.config_entries=NS(async_entries=lambda _d=None:[a,b])
    L.log_held(h,key,True,"x");L.forget_entry(h,a);return int(key not in L._HELD_CONDITIONS.get(h,{}))
print("RESULT other_entry_latch_dropped_by_prefix",run({"x":"sensor.room1"},{"x":"sensor.room10"},"space_limit_dropped:sensor.room10"))
print("RESULT null_unrelated_name",run({"x":"sensor.hall"},{"x":"sensor.room10"},"space_limit_dropped:sensor.room10"))
print("RESULT own_nested_latch_left",1-run({"rooms":[{"entity":"sensor.r7"}]},{"x":"sensor.room10"},"future_stamp:t:sensor.r7"))
