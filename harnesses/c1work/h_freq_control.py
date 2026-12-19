# FrequencyMap.recommend's docstring: "Above every evidenced bucket's reach the answer is the
# highest evidenced frequency". Map evidenced in decile 0 only (range 20-120 Hz, mid 25 Hz),
# target above its reach. Prints 1 when the docstring still names the highest evidenced frequency
# and recommend() answers something else; 0 when they agree (or the claim is reworded).
# NULL=1: a target inside the evidenced reach, where the docstring's "lowest evidenced frequency
# that delivers the target" is checked instead (prints 0 at baseline).
import os, sys; sys.path.insert(0, sys.path[0])
from load import load
m = load('freq_control', sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else None)
fm = m.FrequencyMap()
for _ in range(m.FREQ_MIN_SAMPLES):
    fm.observe(25.0, 2.5, 20.0, 120.0)          # 0.1 kW/Hz in decile 0 (mid 25 Hz -> 2.5 kW)
mids = [mid for mid, _kw in fm._evidenced(20.0, 120.0)]
if os.environ.get('NULL'):
    print(int(fm.recommend(2.0, 20.0, 120.0) != round(min(mids), 1)))
else:
    doc = ' '.join(m.FrequencyMap.recommend.__doc__.split())
    claim = 'the answer is the highest evidenced frequency' in doc
    print(int(claim and fm.recommend(9.0, 20.0, 120.0) != round(max(mids), 1)))
