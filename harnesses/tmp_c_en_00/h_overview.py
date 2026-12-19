"""Render topology.render_text_summary(describe_setup(cfg)) for a config with no sensors and with one;
count empty-slot lines. Run from tree root with PYTHONPATH=tests/hastub."""
import sys; sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import topology as t
for cfg in ({}, {"indoor_temp_entity":"sensor.room"}):
    txt=t.render_text_summary(t.describe_setup(dict(cfg),'en'))
    lines=txt.splitlines()
    empt=[l for l in lines if 'not configured' in l.lower() or 'empty' in l.lower() or '—' in l or ' none' in l.lower()]
    print('cfg',cfg,'lines',len(lines),'empty_marked',len(empt))
    print('  sample:',' | '.join(lines[:12])[:600])
