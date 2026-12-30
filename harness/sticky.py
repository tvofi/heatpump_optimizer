"""After a stand the pump runs again, valve wide open on a tank under the curve: does the false shift leave?"""
import sys; R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R]
from custom_components.heatpump_optimizer import valve_store as V
s=V.ValveCurveShift(); ob=lambda o,t,h,n: (s.observe(o,t,(20.6,),23.,30.,mode="manual",max_flow_c=70.,now_h=h),print(f"h {h:.2f} {n:42s} outlet {o} tank {t} curve 30.0 -> shift {s.current(h):+.1f}"))
ob(30.,45.,0.,"loop runs, valve regulates")
ob(22.,34.,.5,"pump stands, probe cools")
for h in (1.,2.,4.,8.): ob(27.,27.,h,"pump runs, valve open, tank under curve")
ob(30.,40.,9.,"tank charged, valve regulates")
