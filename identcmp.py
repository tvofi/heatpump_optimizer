import glob,os
H=os.environ['HOME']+'/pr/'; L=lambda t:{l.split(' start_price')[0]:l.strip() for f in glob.glob(H+f'z-{t}-*.txt') for l in open(f) if ' start_price ' in l}
a,b=L('c'),L('l'); print(len(a),len(b),'scenarios; same set',set(a)==set(b),'; differing',[k for k in a if a[k]!=b.get(k)])
print('labels asked',len(open(H+'labels.txt').read().split()))
