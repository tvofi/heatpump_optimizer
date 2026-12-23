import subprocess,sys,os,time
H=os.path.expanduser('~'); W=H+'/wm'; P=W+'/custom_components/heatpump_optimizer/'
RES="parsed = prices_from_entity_state(entity_state, cfg.price_vat, cfg.price_surcharge, currency, owner=owner)"
C='coordinator.py';M='price_model.py'
muts=[
("NULL",M,RES,RES+"  # null"),
("PR1-currency-dropped",M,RES,RES.replace(", currency, owner",", owner")),
("PR2-owner-dropped",M,RES,RES.replace(", owner=owner","")),
("W1-vat-second-reader",M,RES,RES.replace("cfg.price_vat","float(config.get('price_vat') or 1.0) if not isinstance(config.get('price_vat'),str) else 1.0")),
("W2-surcharge-raw",M,RES,RES.replace("cfg.price_surcharge","config.get('price_surcharge')")),
("PR3-pending-owner-none",C,"self._current_spot_price(), now, owner=self.entry)","self._current_spot_price(), now, owner=None)"),
("PR4-pending-owner-absent",C,"self._current_spot_price(), now, owner=self.entry)","self._current_spot_price(), now)"),
("W3-settlement-reader-none",C,"hybrid_source.flags_of(self), _live_reader(self), cooling","hybrid_source.flags_of(self), None, cooling"),
("PR5-fetch-currency-none",C,"figure_currency(hass, price_feed(cfg)), owner=self.entry","None, owner=self.entry"),
("PR6-fetch-owner-none",C,"figure_currency(hass, price_feed(cfg)), owner=self.entry","figure_currency(hass, price_feed(cfg)), owner=None"),
]
env={**os.environ,"PYTHONPATH":"tests/hastub"}
for n,f,o,r in muts:
    s=open(P+f).read(); assert s.count(o)==1,(n,s.count(o))
    open(P+f,'w').write(s.replace(o,r))
    try:
        ps=[(k,subprocess.Popen([sys.executable,k],cwd=W,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)) for k in (H+'/p/ent.py',H+'/p/plan.py','tests/features_cycle.py')]
        for k,p in ps:
            out=p.communicate(timeout=100)[0]
            bad=[l.strip()[:150] for l in out.splitlines() if l.startswith('  FAIL') or 'Error' in l][:2]
            print(n,os.path.basename(k),'exit',p.returncode,'KILLED' if p.returncode else 'survived',bad,flush=True)
    finally: open(P+f,'w').write(s)
