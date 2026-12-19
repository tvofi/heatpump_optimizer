# toolchain.py.md's verb synopsis vs the verb's argparse flags.
import re,sys
verb=sys.argv[1]
s=open('tools/audit/seat/toolchain.py').read()
var={'behind':'b','promote':'p'}[verb]
flags=set(re.findall(rf'^\s+{var}\.add_argument\("(--[\w-]+)"',s,re.M))
d=' '.join(open('tools/audit/seat/instruments/toolchain.py.md').read().split())
doc=set(re.findall(r'--[\w-]+',' '.join(re.findall(rf'`{verb} [^`]*`',d))))
miss=sorted(flags-doc)
print(f"VERB={verb} CODE_FLAGS={len(flags)} UNDOCUMENTED={len(miss)} {' '.join(miss)}")
