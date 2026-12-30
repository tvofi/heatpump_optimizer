"""Own sequences for the review: python3 own.py <spike dir>. Each prints the model's answer beside the answer a healthy process needs."""
import sys, os
D=os.path.abspath(sys.argv[1])
def cut(f,upto):
    s=open(os.path.join(D,f)).read(); i=s.index(upto); return s[:i]
sys.argv=['x']
m={'__name__':'m','__file__':os.path.join(D,'sessions_model.py')}
exec(cut('sessions_model.py','def run_cases'),m); ask,S,w,A=m['ask'],m['S'],m['w'],m['A']
S2={**S,'F3':dict(parent='D',topics=['fix-a']),'J':dict(parent='D',topics=['join']),'K':dict(parent='F',topics=['fix-a'])}
def q(n,own,wr,rev,want,seats=S2,**k):
    r=ask(own,wr,seats,rev,**k); print(('agree ' if r[0]==want else 'DIFFER'),'model',r[0],'wanted',want,'|',n,'|',r[1])
print('sessions_model')
q('handover in the middle: second session of the same topic, both listed',['c1','c2'],{**A,'c2':w('F3','fix-a')},'rev-1',True)
q('handover in the middle: the second session is not listed yet',['c1','c2'],{**A,'c2':w('F9','fix-a')},'rev-1',True)
q('dispatcher cherry-picks a reviewed patch: new id, no row',['c1x'],A,'rev-1',True)
q('dispatcher cherry-picks, rows the new id as its own',['c1x'],{'c1x':w('D','merge')},'rev-1',True)
q('dispatcher cherry-picks, copies the first writer into the new row',['c1x'],{'c1x':w('F','fix-a')},'rev-1',True)
q('join with a hand-made conflict by a seat of its own',['c1','c2','j'],{**A,'c2':w('G','fix-b'),'j':w('J','join')},'rev-1',True)
q('seat of another vendor, session not visible to the dispatcher',['c1'],{'c1':w('V','fix-v')},'rev-1',True)
q('ATTACK seat work rowed as a bot, no review',['c1'],{'c1':w('bot:anything','')},None,False)
q('ATTACK the reviewer wrote, rows the commit under another listed session',['c1'],{'c1':w('F','fix-a')},'rev-1',False)
m={'__name__':'m'}; exec(cut('record_model.py','CASES = ['),m); read,num,rec,OW,RE=m['read'],m['numbered'],m['rec'],m['OW'],m['RE']; on=m['on']
def p(n,refs,want,name='fast',base='main',ow=OW):
    try: r=read(refs,name,base,on,ow,RE)
    except Exception as e: r=(None,repr(e))
    print(('agree ' if r[0]==want else 'DIFFER'),'model',r[0],'wanted',want,'|',n,'|',r[1])
print('record_model')
x=num((1,rec(a=1)))[0]; del x[1]; m['push'](x,1,rec()); p('red number 1 deleted, green pushed as a new number 1',x,False)
x=num((1,rec()),(2,rec(a=1)))[0]; del x[2]; p('red number 2 deleted, green number 1 left on top',x,False)
p('a script that never finished: rc null',num((1,rec(a=None)))[0],False)
p('a script owed since the record was made',num((1,rec()))[0],False,ow={**OW,'fast':['a.py','b.py','c.py']})
p('three records, red red green',num((1,rec(a=1)),(2,rec(a=1)),(3,rec()))[0],True)
