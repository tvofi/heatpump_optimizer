"""Reviewer's rosters against roster_lib.done_why. want = what the owner's rule of 2026-12-31 asks; built with roster_edit's own operations where a line says ops."""
import sys, subprocess, copy
sys.path.insert(0, 'tools/audit/seat')
import roster_lib as R, roster_edit as E
sha = subprocess.run(['git','log','-1','--format=%h','--abbrev=10','origin/main','--','tools/audit/seat/roster_lib.py'],capture_output=True,text=True).stdout.strip()
F = ['tools/audit/seat/roster_lib.py']
OWN = f"the group's own commit [implemented: {sha}]"
def g(n, stage, *c): return {'group': n, 'files': F, 'carry': list(c), 'resume': {'stage': stage}}
def read(*gs):
    r = {'groups': copy.deepcopy(list(gs))}; R.derive_done(r, '.', 'wave-r13-groups.json')
    return {x['group']: (x['resume']['stage'], x.get(R.UNPROVEN)) for x in r['groups']}
T, D = 'round13 register D14-k1-1', 'x dismissed'
bad = 0
def case(name, want, *gs, who='R13-A'):
    global bad
    st, why = read(*gs)[who]; got = 'done' if st == 'done' else 'open'
    rest = {k: v[0] for k, v in read(*gs).items() if k != who}
    bad += got != want
    print(f"{'ok   ' if got == want else 'WRONG'} want {want} got {got} | {name} | others {rest} | {why}")
A = lambda to, t=T: g('R13-A', 'done', OWN, f'{t} [moved: {to}]')
I = f' [implemented: {sha}]'; X = ' [dismissed: not a defect]'
print('-- chains, circles, receivers')
case('null: only the own commit', 'done', g('R13-A','done',OWN))
case('null: only a dismissed carry, no implemented one', 'open', g('R13-A','done',T+X))
case('null: only a moved carry, no implemented one', 'open', g('R13-A','done',T+' [moved: R13-B]'), g('R13-B','in-progress',T))
case('receiver live, pending', 'done', A('R13-B'), g('R13-B','in-progress',T))
for s in ('done','carries-open','refused','refuted','deferred','absorbed'):
    case(f'receiver became {s}, pending', 'open', A('R13-B'), g('R13-B',s,T))
case('receiver done, implemented', 'done', A('R13-B'), g('R13-B','done',T+I))
case('receiver removed', 'open', A('R13-B'))
case('chain of 4 to a live one', 'done', A('R13-B'), g('R13-B','done',T+' [moved: R13-C]'), g('R13-C','done',T+' [moved: R13-D]'), g('R13-D','not-started',T))
case('chain of 4 to a finished one', 'open', A('R13-B'), g('R13-B','done',T+' [moved: R13-C]'), g('R13-C','done',T+' [moved: R13-D]'), g('R13-D','done',T))
case('chain, last group removed', 'open', A('R13-B'), g('R13-B','done',T+' [moved: R13-C]'))
case('circle A B A', 'open', A('R13-B'), g('R13-B','in-progress',T+' [moved: R13-A]'))
case('circle past the start, B C B', 'open', A('R13-B'), g('R13-B','done',T+' [moved: R13-C]'), g('R13-C','done',T+' [moved: R13-B]'))
case('move to itself', 'open', A('R13-A'))
case('replaced move judged by the new group', 'done', g('R13-A','done',OWN,T+' [moved: R13-B] [moved: R13-C]'), g('R13-B','done',T), g('R13-C','in-progress',T))
case('replaced move, new group finished', 'open', g('R13-A','done',OWN,T+' [moved: R13-B] [moved: R13-C]'), g('R13-B','in-progress',T), g('R13-C','done',T))
case('wrapped copy (the live rosters form)', 'done', A('R13-B'), g('R13-B','in-progress','Routed from R13-A (merged in #1): '+T))
case('receiver a sink (files [], no pr/issue/fix), pending', 'open', A('R13-B'), {**g('R13-B','in-progress',T),'files':[]})
print('-- same text twice at the receiver')
case('one copy implemented, one pending, receiver done', 'done', A('R13-B'), g('R13-B','done',T,T+I))
for s in ('done','refused'):
    case(f'pending copy, other copy dismissed as its duplicate, receiver {s}', 'open', A('R13-B'), g('R13-B',s,'Routed from R13-A (merged in #1): '+T, T+' [dismissed: duplicate of carry 0]'))
print('-- another carry whose text contains this one; the receiver never got it')
L = 'round13 register D14-k1-12'
case('id is a prefix of another id, that one implemented', 'open', A('R13-B'), g('R13-B','done',OWN,L+I))
case('id is a prefix of another id, that one dismissed', 'open', A('R13-B'), g('R13-B','done',OWN,L+X))
case('id is a prefix of another id, that one pending at a live group', 'open', A('R13-B'), g('R13-B','in-progress',L))
case('a carry that cites it', 'open', A('R13-B'), g('R13-B','done','Harness of '+T+' is noisy off Linux: pin the seed'+I))
print('-- and the receiver did get it: it is pending there, receiver finished')
case('the exact text pending, the other id implemented', 'open', A('R13-B'), g('R13-B','done',T,L+I))
case('same, receiver refused: is the carry open anywhere?', 'open', A('R13-B'), g('R13-B','refused',T,L+I))
case('null: the other id does not contain it', 'open', A('R13-B'), g('R13-B','done',T,'round13 register D14-k2-12'+I))
print('-- through the operations: append, move, implement the longer one, finish')
r = {'groups': [g('R13-A','in-progress',OWN,T), g('R13-B','in-progress',L)]}
E.op_mark_carry(r,'R13-A','1',None,'moved','R13-B')
E.op_mark_carry(r,'R13-B','0',None,'implemented',sha)
for n in ('R13-A','R13-B'): r['groups'][['R13-A','R13-B'].index(n)]['resume']['stage']='done'
case('ops: move without the append, longer id implemented', 'open', *r['groups'])
print('  the text in the roster unmarked anywhere:', any(R.carry_text(c)==T and not R.carry_mark(c) for x in r['groups'] for c in x['carry']))
print('-- mark-carry on a moved mark')
def op(kind, arg, start, **st):
    r={'groups':[g('R13-A','carries-open',OWN,start)]+[g('R13-'+k,v,T) for k,v in st.items()]}
    try: E.op_mark_carry(r,'R13-A','1',None,kind,arg); return r['groups'][0]['carry'][1]
    except E.Refuse as e: return 'REFUSED '+str(e)[:110]
M=T+' [moved: R13-B]'
for a in (('moved','R13-C',M),('moved','R13-B',M),('moved','R13-A',M),('moved','R13-Z',M),('dismissed','no',M),('implemented',sha,M),('moved','R13-C',T+X),('moved','R13-C',T+I),('moved','R13-D',M)):
    print('  ',a[0],a[1],'on',a[2][len(T):],'->',op(*a,B='done',C='in-progress',D='done'))
print('   blank carry text:', repr(R.carry_text(' [moved: R13-B]')), read(g('R13-A','done',OWN,' [moved: R13-B]'),g('R13-B','in-progress','anything'))['R13-A'])
print('WRONG readings', bad)
