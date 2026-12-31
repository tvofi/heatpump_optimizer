"""Reviewer's second attack: roster_lib._unsettled directly (no git), text form and copies. want: done = settled, open = not."""
import sys; sys.path.insert(0,'tools/audit/seat'); import roster_lib as R
S=' [implemented: 0123456789]'; X=' [dismissed: not a defect]'; n=[0,0]
def g(stage,*c): return {'files':['a.py'],'carry':list(c),'resume':{'stage':stage}}
def case(kind,name,want,text,**gs):
    G={'A':g('done')}|gs
    why=R._unsettled(R.carry_text(text+' [moved: B]'),'B',G,{'A'}); got='open' if why else 'done'
    n[0]+=got!=want; n[1]+=1; print(f"{'ok   ' if got==want else 'WRONG'} {kind} want {want} got {got} | {name} | {why}")
T='round13 register D14-k1-1'; W='Routed from A (merged in #1): '
w=lambda *a,**k: case('settle-wrong',*a,**k); r=lambda *a,**k: case('keep-open ',*a,**k)
w('null: other text','open',T,B=g('done','other'+S))
w('citation ending in ": " and the text','open',T,B=g('done','The harness is noisy on this one, not on: '+T+S))
w('same, live group, pending','open',T,B=g('in-progress','Wait for the group that owns: '+T))
w('list ending in the text without colon-space','open',T,B=g('done','see:'+T+S))
w('newline after the colon','open',T,B=g('done','see:\n'+T+S))
w('text then more words','open',T,B=g('done',T+', comment half only'+S))
w('other text whose last clause is the short text','open','null control',B=g('done','D3 fix owes: a null control'+S))
w('mark inside the text, not at its end','open',T,B=g('done',T+S+' but only half'))
w('mark inside, the last mark another','open',T,B=g('done',T+S+' but only half'+X))
w('mark with no space before it is text','open',T,B=g('done',T+'[implemented: 0123456789]'))
w('empty text, other carries','open','',B=g('done','other'+S))
w('empty text, a carry ending in ": "','open','',B=g('done','note: '+S))
w('blank dismissal','open',T,B=g('done',T+' [dismissed:  ]'))
w('case differs','open',T,B=g('done',T.upper()+S))
w('wrapped, pending at a refused group','open',T,B=g('refused',W+T))
w('two copies, two destinations: B pending+done, C implemented, only B named','open',T,B=g('done',T),C=g('done',T+S))
w('two copies: one moved to implemented, one pending at finished','open',T,B=g('done',T+' [moved: C]',T),C=g('done',T+S))
w('two copies: one moved to finished-pending, one dismissed','open',T,B=g('done',T+' [moved: C]',T+X),C=g('done',T))
w('implemented mark replaced by a move','open',T,B=g('done',T+S+' [moved: C]'),C=g('done',T))
r('exact implemented','done',T,B=g('done',T+S)); r('wrapped implemented','done',T,B=g('done',W+T+S))
r('wrapped twice down a chain','done',T,B=g('done',W+T+' [moved: C]'),C=g('in-progress','From B: '+W+T))
r('From / Re-routed from','done',T,B=g('done','From A (merged in #1, not built there): '+T+S,'Re-routed from A: '+T+X))
r('implemented beside pending','done',T,B=g('done',T,T+S)); r('implemented beside a circle','done',T,B=g('done',T+' [moved: A]',T+S))
r('dismissed beside a live pending','done',T,B=g('in-progress',T+X,T))
r('text with a colon, brackets, inner mark','done','a: b [x] [implemented: 01] c',B=g('done','From A: a: b [x] [implemented: 01] c'+S))
r('multi-line text, whole copy','done','l1\nl2: x',B=g('done',W+'l1\nl2: x'+S))
r('two marks on the copy (replaced sha)','done',T,B=g('done',T+S+' [implemented: 9876543210]'))
r('copy with white space at its end','done',T,B=g('done',T+' '+S)); r('moved text has white space at its end','done',T+' ',B=g('done',T+S))
r('moved text is itself wrapped, copy is bare','done',W+T,B=g('done',T+S)); r('words after the text','done',T,B=g('done',W+T+' (items 1, 2)'+S))
r('live pending copy beside one moved back in a circle','done',T,B=g('in-progress',T,W+T+' [moved: A]'))
print('WRONG',n[0],'of',n[1])
