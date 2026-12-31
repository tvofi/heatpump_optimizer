import sys; sys.path.insert(0,"dev/audit/rounds/round13/D16/s1")
from rig import *
for unit in ("indoor","flow","return"):
  for on,o in (("tuya",TUYA),("modbus",MODBUS),("split",SPLIT)):
    for sw in (None,"on"):
      for st in KW:
        m = "Heat + DHW" if on=="modbus" else "Heating" if on=="split" else "Heating + DHW"
        try:
          c=coordinator(st,options=o,mode=m,unit=unit,switch=sw)
          w=run(c,at(2)); settle(c,w)
          print(unit,on,sw,st,w,readings(c))
          if st=="dhw-only": 
            w=run(c,T0+timedelta(hours=5)); settle(c,w); print("   ->baseline",w,readings(c))
        except Exception as e:
          import traceback; traceback.print_exc(); raise SystemExit
