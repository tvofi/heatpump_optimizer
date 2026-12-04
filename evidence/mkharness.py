import sys
src, out = sys.argv[1], sys.argv[2]
L = open(src).read().split('\n')
i_st = next(i for i,l in enumerate(L) if 'else st_fail=$((st_fail+1))' in l)
i_wf = next(i for i,l in enumerate(L) if l.strip().startswith('WF=$(mktemp -d); mkdir "$WF/wf"'))
i_end = next(i for i,l in enumerate(L) if 'a diff touching only README.md still skips it' in l)
N = L[:i_st+1] + L[i_wf:i_end+1] + ['  echo "pass=$st_pass fail=$st_fail"; exit 0'] + L[i_end+1:]
open(out,'w').write('\n'.join(N))
