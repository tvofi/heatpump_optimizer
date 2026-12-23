import sys
for f in sys.argv[1:]:
    L=open(f'/root/rev/ev/{f}.log').read().splitlines()
    print('==',f,[l[:330] for l in L if 'FAIL' in l][:4],L[-3:])
