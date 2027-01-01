"""The head's _sc_loop with one added argument: hold, minutes in which the compressor is held off."""
import sys,ast,math; from pathlib import Path
T=Path(sys.argv[1]); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
src=(Path(sys.argv[2])/"tests/plants.py").read_text(); P.math=math
n=next(n for n in ast.parse(src).body if getattr(n,"name","")=="_sc_loop"); s=ast.get_source_segment(src,n)
for a,b in (("dark=(),","dark=(), hold=(),"),("            dt = 1 / 6\n","            dt = 1 / 6\n            if m in hold:\n                on, off_min, kw = False, 0.0, 0.0\n")): assert s.count(a)==1,a; s=s.replace(a,b)
import os
if os.environ.get('HYST')=='0': s=s.replace('hyst=True, lift','hyst=False, lift')
exec(compile(s,"l","exec"),P.__dict__); PA=P._fb_pa
