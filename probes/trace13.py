import json,sys
sys.argv=["own_homes.py","0","0","/dev/null"]
import own_homes as o
o.TRACE=True
o.run(13)
