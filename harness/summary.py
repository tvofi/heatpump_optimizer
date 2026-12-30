"""summary.py <log>...: ok count, FAIL/STOP lines and the last error of a test log."""
import re, sys, os
for p in sys.argv[1:]:
    L = open(p, errors='replace').read().splitlines()
    F = [l for l in L if re.match(r'\s*(FAIL|STOP|STOPS|EXIT)\b', l)]; E = [l for l in L if re.match(r'\w*(Error|Exception)\b.*:', l)]
    print('==', os.path.basename(p), 'ok', sum(l.strip().startswith('ok ') for l in L), 'last:', (L or [''])[-1][:80])
    for l in F[:40]: print('   ', l.strip()[:int(os.environ.get('W', 230))])
    if E: print('    E', E[-1][:200])
