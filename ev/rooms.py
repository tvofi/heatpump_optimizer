"""The planned room, hour by hour, and what the day costs, head against v11.3.5."""
import pickle, sys
import numpy as np
for f in sys.argv[1:]:
    g = pickle.load(open(f, 'rb')); r = g['room'][1:]
    print(f"{f.rsplit('/', 1)[-1][:-4]:42s} min {r.min():.2f} last {r[-1]:.2f} hours under 20: {(r < 19.95).sum() / 4:5.2f} under 19: {(r < 19).sum() / 4:5.2f} | space {g['pw'].sum() / 4:5.1f} dhw {g['dq'].sum() / 4:4.1f} source {0 if g['sq'] is None else g['sq'].sum() / 4:5.1f} kWh | steps {len(g['pw'])} full power {(g['pw'] + g['dq'] > 7.9).sum() / 4:.1f} h idle {(g['pw'] < .05).sum() / 4:.1f} h | buffer max {g['buf'].max():.1f} start room {g['state']['room_temperature']:.2f}")
    print('   every 2 h', ' '.join(f"{x:.1f}" for x in r[7::8]))
