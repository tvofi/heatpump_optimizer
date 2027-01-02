import json,sys
for l in open(sys.argv[1]):
    if not l.startswith('{'): print(l); continue
    d=json.loads(l); c=d['cand']
    print(d['K'],d['kind'],*[f"{k}={d[k]}" for k in('uas','split','found','slab','floor') if k in d and d[k] not in('open',False)],'| whole',d['whole'],'quick0',d['quick_today'][1],'noise %.1e'%(abs(d['quick_today'][0])/abs(d['J_today'])),'| first',d['first']['J'],d['first']['pi'],'| found: ceil',c[0]['pi_ceil'],'pump',c[0]['pi_pump'],'top',c[1]['pi_ceil'],c[1]['pi_pump'],c[1]['pi_top'],'| held',c[0]['held'],c[1]['held'],'gain',c[0]['gain'],c[1]['gain'],'| bind',d.get('bind',{}).get('mean'),'shift',d.get('bind',{}).get('shift_mean'),d.get('bind',{}).get('shift_max'),'water',d.get('bind',{}).get('water'),'| bill',d.get('bill',{}).get('gain'),d.get('bill',{}).get('first'),'| if',d.get('gain_if'),'again',d.get('again'),d.get('null_again'))
