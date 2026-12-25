import glob,collections
rows=[]
for f in glob.glob('<run>/sweep.?.tsv'):
    for l in open(f):
        p=l.rstrip('\n').split('\t')
        if len(p)==10 and p[1]: rows.append(p)
rows.sort(key=lambda p:(int(p[1]),p[0]))
open('<out>/logs/drawing_sweep.tsv','w').write('arm\tline\tfunction\ttext\tcells_changed\tcells_with_defect\tcells_off_convention\tcrossings\tlayouts\tkinds\n'+''.join('\t'.join(p)+'\n' for p in rows))
print(len(rows))
by=collections.defaultdict(lambda:[0,0,0,0,0])
for p in rows:
    c,h,v,x=map(int,p[4:8]); b=by[(p[2],p[0].split('=')[0].split(' of')[0])]; b[0]+=1; b[1]+=c==0; b[2]+= c>0 and h==0 and v==0 and x<=2599; b[3]+= 0<h<10; b[4]+= h>=10 or v>=10
print('function|arm : arms, no cell changes, changes w/o defect, defect in <10 cells, >=10')
for k,v in sorted(by.items()): 
    if k[0] in('processTagRouting','processInsertManifolds','processCouple','processGeometry','processNetwork','processPlace','processLabelBoxes'): print(k,v)
