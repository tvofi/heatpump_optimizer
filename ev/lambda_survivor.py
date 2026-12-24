"""Reviewer-built, round 5: a hub only read inside a lambda beside the callable. argv: <tool tree> <fixture tree>."""
from pathlib import Path
exec((Path(__file__).parent/'delta_probe_r3.py').read_text().split('P={')[0])
print('hub read in a lambda beside the callable:',hub('self.hass.run(_bump, lambda: 1 if %s is None else 2)'%H))
