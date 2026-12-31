import sys;r=sys.argv[1];sys.path[:0]=[r+'/tests',r+'/tests/hastub',r+'/custom_components']
import guard_pins as g
d=g._step_speed_prepared_plant_pins();print(len(d),[k for k,v in d.items() if not v])
