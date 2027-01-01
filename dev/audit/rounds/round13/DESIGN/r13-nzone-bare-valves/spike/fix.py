s=open("edit1.py").read()
a=s.index('sub("valves.c"'); b=s.index('sub("bare.py"')
s=s[:a]+s[b:]
import re
i=s.index('    ("np.maximum(c[0], np.where'); j=s.index('\n',i)
s=s[:i]+s[j+1:]
s=s.replace('        if stand is not None: stand = np.where(can, stand, h["want"])\n','')
open("edit1.py","w").write(s)
