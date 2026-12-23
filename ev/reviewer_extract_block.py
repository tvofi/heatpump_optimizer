import sys
src=open('tests/card.mjs').read().split('\n')
i=next(k for k,l in enumerate(src) if 'R11-OWNER-SETUP-PROCESS-VIEW P2: the setup tab' in l)
a=next(k for k in range(i,len(src)) if src[k]=='{'); b=next(k for k in range(a,len(src)) if src[k]=='}')
# prelude: through the end of `function check`
c=next(k for k,l in enumerate(src) if l.startswith('function check(')); c=next(k for k in range(c,len(src)) if src[k]=='}')
sv=next(k for k,l in enumerate(src) if 'svgOf' in l and (l.startswith('const')or l.startswith('function')))
se=sv if src[sv].rstrip().endswith(';') else next(k for k in range(sv,len(src)) if src[k] in('}','};'))
out=src[:c+1]+src[sv:se+1]+src[a:b+1]
open('tests/pv_only.mjs','w').write('\n'.join(out)+'\n')
print(a+1,b+1,c+1,sv+1,se+1)
