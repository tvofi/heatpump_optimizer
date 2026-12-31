"""compare.py: the pair table of the r13 trial. Run in a checkout that holds the script half's tokens.tsv
(refs/heads/probe/pre-t-run-r13-trial-pairs-script): python3 compare.py tokens.tsv. Seat figures are copied from each RESULT.md."""
import sys, statistics as st, datetime as dt
KINDS = ('input', 'cache_written', 'cache_read', 'output')
PAIRS = [('compact-plugin-root', 'compact-state-dir'), ('probe-dismiss-message', 'probe-log-line'),
         ('plan-measurement', 'plan-score-diff'), ('plan-open-cards', 'plan-replan'), ('lint-policy-symbols', 'lint-brief-symbols')]
# script: seconds from first action to accepted body (the script half's RESULT.md)
SCRIPT_S = [188, 193, 211, 168, 1928]
# seat: (author start, author end, review start, review end), UTC on 2026-12-31
SEAT_T = [('16:50:13', '16:56:30', '17:04:01', '17:08:00'), ('16:50:16', '16:55:47', '17:04:11', '17:12:58'),
          ('16:50:21', '16:55:23', '17:04:07', '17:12:02'), ('16:50:27', '16:57:26', '17:09:45', '17:13:01'),
          ('16:50:28', '17:15:31', '17:27:19', '18:03:49')]
SEAT_AUTHOR = [(33, 56102, 1172968, 5887), (33, 61012, 1202840, 6141), (44, 59214, 1683432, 8191), (32, 53446, 1250813, 6026),
               (60 + 12, 87996 + 39221, 2966214 + 136401, 19837 + 5545)]
SEAT_REVIEW = [(25, 74634, 980339, 10168), (40, 138021, 1472808, 21082), (39, 107281, 1133266, 17448), (23, 73521, 863900, 10370),
               (41, 115362, 1939372, 18495)]
def add(*v): return [sum(x) for x in zip(*v)]
agents, lead = {}, {}
for l in open(sys.argv[1]):
    c = l.rstrip('\n').split('\t')
    if c[0] == 'change' or c[1] == 'all': continue
    d = lead if c[1] == 'lead' else agents
    d[c[0]] = add(d.get(c[0], [0] * 4), [int(x) for x in c[4:8]])
agents['compact-plugin-root'] = [26, 144254, 451859, 6261]  # earlier trial's agents; not in tokens.tsv
def secs(a, b): return (dt.datetime.strptime(b, '%H:%M:%S') - dt.datetime.strptime(a, '%H:%M:%S')).total_seconds()
T = {'author+review active': [secs(a, b) + secs(c, d) for a, b, c, d in SEAT_T],
     'author only': [secs(a, b) for a, b, c, d in SEAT_T],
     'author start to review end': [secs(a, d) for a, b, c, d in SEAT_T]}
seat_tok = [add(a, r) for a, r in zip(SEAT_AUTHOR, SEAT_REVIEW)]
with_lead = [add(agents[s], lead[s]) for s, _ in PAIRS]
no_lead = [agents[s] for s, _ in PAIRS]
def line(name, script, seat):
    r = [a / b for a, b in zip(script, seat)]; inv = [b / a for a, b in zip(script, seat)]
    loo = [st.median(r[:i] + r[i + 1:]) for i in range(5)]
    print(f"{name:44s} " + ' '.join(f'{x:5.2f}' for x in r) +
          f" | med {st.median(r):.2f} min {min(r):.2f} max {max(r):.2f} | drop-one {min(loo):.2f}-{max(loo):.2f}"
          f" | one more at either end {st.median(r + [0]):.2f}-{st.median(r + [1e9]):.2f} | swapped {st.median(inv):.2f}")
print('script/seat per pair 1..5')
for k, v in T.items(): line('time, seat = ' + k, SCRIPT_S, v)
for lbl, s in (('lead in script, seat lead not recorded', with_lead), ('no lead on either side', no_lead)):
    line(f'tokens all, {lbl}', [sum(x) for x in s], [sum(x) for x in seat_tok])
    for i, k in enumerate(KINDS): line(f'  {k}', [x[i] for x in s], [x[i] for x in seat_tok])
print('\npair\tside\tseconds\tauthor_or_agents(in,cw,cr,out)\treview\tlead')
for n, (s, t) in enumerate(PAIRS):
    print(n + 1, s, SCRIPT_S[n], agents[s], 'in agents', lead[s], sep='\t')
    print(n + 1, t, T['author+review active'][n], list(SEAT_AUTHOR[n]), list(SEAT_REVIEW[n]), 'not recorded', sep='\t')
