import sys,re
m,root=sys.argv[1:]
N='blueprints/automation/notifications.yaml'
def sub(p,a,b):
    f=f'{root}/{p}';s=open(f).read();assert s.count(a)==1,(m,s.count(a));open(f,'w').write(s.replace(a,b))
g="data.saving_includes_wood and data.saving_wood_cost == 'not_counted'"
B='blueprints/automation/'
flt='            integration: heatpump_optimizer\n'
if m=='M5': sub(N,g,'data.saving_sek is not none and data.saving_includes_wood')
if m=='M6': sub(N,g,'data.saving_includes_wood')
if m=='M7':
    f=f'{root}/{N}';b=open('/root/base/'+N).read();s=open(f).read()
    st=lambda t:(t.index('                ',t.index('title: Heat pump optimizer, input stale')+60),t.index('      - alias: Plan gone stale'))
    i,j=st(s);k,l=st(b);open(f,'w').write(s[:i]+b[k:l]+s[j:])
if m=='M8': sub(N,"round(0, default='?')",'round(0)')
if m=='M9': sub(N,'if age is none','if age is not none')
for k,p in dict(M10='charge_ev_from_grid_headroom',M11='economy_mode_on_price_peak',M12='notify_on_manual_plan',M13='notify_wood_cheaper_window').items():
    if m==k: sub(B+p+'.yaml',flt,'')
if m=='M14': sub(B+'charge_ev_from_grid_headroom.yaml',flt+'            domain: sensor',flt+'            domain: binary_sensor')
if m=='M15':  # test-line revert named in the body
    sub('tests/entities.py','for _bp_plat in integration.PLATFORM_LIST:','for _bp_plat in const.PLATFORMS:')
