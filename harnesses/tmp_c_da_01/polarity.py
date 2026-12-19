import json,re,sys
S=sys.argv[1]; d=json.load(open(S+'/tmp_c_da_01/checks.json'))
PAIRS={'never':(r'\bnever\b',r'\baldrig\b'),'always':(r'\balways\b',r'\baltid\b'),
'above':(r'\babove\b|\bover\b|\bhigher\b|\bwarmer\b|\bmore than\b|\bexceed',r'\bover\b|\bhøjere\b|\bvarmere\b|\bmere end\b|\boverstiger'),
'below':(r'\bbelow\b|\bunder\b|\blower\b|\bcolder\b|\bless than\b|\bbeneath\b',r'\bunder\b|\blavere\b|\bkoldere\b|\bmindre end\b|\bneden'),
'min':(r'\bminimum\b|\bat least\b|\bmin\b',r'\bminimum\b|\bmindst\b|\bmindste\b|\bmin\b'),
'max':(r'\bmaximum\b|\bat most\b|\bmax\b|\bcap',r'\bmaksimum\b|\bhøjst\b|\bmaks\b|\bloft\b|\bbegræns|\bmaksimal'),
'off':(r'\boff\b|\bdisabl',r'\bfra\b|\bslukket\b|\bdeaktiv'),
'on':(r'\bon\b|\benabl',r'\btil\b|\btændt\b|\baktiv'),
}
n=0
for u,r in d.items():
    if r['kind']!='claim' or ' || ' in r['en']: continue
    e=r['en']; da=r['da']; fl=[]
    for k,(re_,rd) in PAIRS.items():
        a=len(re.findall(re_,e,re.I)); b=len(re.findall(rd,da,re.I))
        if (a==0)!=(b==0) and k in ('never','always','above','below','max','min'): fl.append(f'{k}:{a}/{b}')
    if fl:
        n+=1; print(u.split('#')[1],'|',fl,'\n  EN:',e,'\n  DA:',da)
print('polarity flagged',n)
