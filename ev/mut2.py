import subprocess,sys,os
H=os.path.expanduser('~'); w=sys.argv[1]; W=H+'/'+w; P=W+'/custom_components/heatpump_optimizer/'
RES="        cfg = EntryConfig.from_mapping(config)\n        parsed = prices_from_entity_state(entity_state, cfg.price_vat, cfg.price_surcharge, currency, owner=owner)"
OLD='''        try:
            vat = float(config.get(CONF_PRICE_VAT, DEFAULT_PRICE_VAT) or 1.0)
            extra = float(
                config.get(CONF_PRICE_SURCHARGE, DEFAULT_PRICE_SURCHARGE) or 0.0
            )
        except (TypeError, ValueError):
            vat, extra = 1.0, 0.0
        parsed = prices_from_entity_state(entity_state, vat, extra, currency, owner=owner)'''
C='coordinator.py';M='price_model.py'
S=['tests/features_surface.py','tests/features_inputs.py','tests/features_model.py','tests/features_actuation.py','tests/guard_pins.py']
g={ 'wm':[("W1b-old-parse",M,RES,OLD.replace('CONF_PRICE_VAT','"price_vat"').replace('CONF_PRICE_SURCHARGE','"price_surcharge"').replace('DEFAULT_"price_vat"','1.0').replace('DEFAULT_"price_surcharge"','0.0').replace('DEFAULT_PRICE_VAT','1.0').replace('DEFAULT_PRICE_SURCHARGE','0.0'),[H+'/p/ent.py']),
 ("PR3-pending-owner-none",C,"self._current_spot_price(), now, owner=self.entry)","self._current_spot_price(), now, owner=None)",S)],
 'wm2':[("W3-settlement-reader-none",C,"hybrid_source.flags_of(self), _live_reader(self), cooling","hybrid_source.flags_of(self), None, cooling",S),
  ("PR4-pending-owner-absent",C,"self._current_spot_price(), now, owner=self.entry)","self._current_spot_price(), now)",S)],
 'wm3':[("PR2-owner-dropped",M,RES,RES.replace(", owner=owner",""),S+[H+'/p/latch.py']),("PR6-fetch-owner-none",C,"figure_currency(hass, price_feed(cfg)), owner=self.entry","figure_currency(hass, price_feed(cfg)), owner=None",S)]}
env={**os.environ,"PYTHONPATH":"tests/hastub"}
for n,f,o,r,ss in g[w]:
    s=open(P+f).read(); assert s.count(o)==1,(n,s.count(o))
    open(P+f,'w').write(s.replace(o,r))
    try:
        for k in ss:
            p=subprocess.run([sys.executable,k],cwd=W,env=env,capture_output=True,text=True); out=p.stdout+p.stderr
            bad=[l.strip()[:170] for l in out.splitlines() if l.startswith('  FAIL') or 'Error:' in l and 'disk full' not in l][:3]
            print(n,os.path.basename(k),'exit',p.returncode,'KILLED' if p.returncode else 'survived',bad,flush=True)
    finally: open(P+f,'w').write(s)
