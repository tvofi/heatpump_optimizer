import re,sys
s=open('tests/card.mjs').read().split('\n')
helpers=s[:486]
def find(t,a=0): return next(i for i in range(a,len(s)) if t in s[i])
i=find('const slotStates'); 
j=i
while not s[j].rstrip().endswith(';') or s[j].startswith('  '): j+=1
a=find("A step runs above 0.1 kW, the program's own rule"); b=find("the last and next run of an idle circuit include")
body=s[a:b+1]
probe=open(sys.argv[1]).read() if len(sys.argv)>1 else ''
open('tests/zz_probe.mjs','w').write('\n'.join(helpers+s[i:j+1]+['{']+body+[probe,'}','console.log("fails",fails);process.exit(fails?1:0);']))
print(i,j,a,b); print('\n'.join(s[i:j+1]))
