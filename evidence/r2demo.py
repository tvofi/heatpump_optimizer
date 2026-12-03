import sys; sys.path[:0]=["tests","custom_components","tests/hastub"]
import replay
rows={"sensor.row.tank_close":[1.0,3.0,1.0,3.0,3.0]}; inp={"sensor.in":[1.0,3.0,1.0,3.0,2.0]}
keys={"sensor.row":["a","a","b","c","d"]}  # held at cycle 1, turned over c->d at cycle 4 onto a stuck 3.0
print("held cycles", replay.unturned(keys)); print("offenders", replay.frozen_offenders(rows, inp, replay.unturned(keys)))
