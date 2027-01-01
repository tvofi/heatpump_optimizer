"""fuzz.py with the walk never asking what the tank can back (a null control: this must differ)."""
import sys; src=open("fuzz.py").read(); src=src.replace("res={}\n","zp.tank_bounded_draw=lambda drawn,*a: drawn\nres={}\n",1)
exec(compile(src,__file__,"exec"))
