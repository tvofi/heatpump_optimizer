import sys; sys.path.insert(0,"tools/audit/classes"); import n_finally_return as n
T=[("jump","label: { try{}finally{ break label; } }"),("jump","for(;;){ try{}finally{ { break; } } }"),("jump","function f(){ try{}finally{ try{ return 1; } catch(e){} } }"),
("jump","function f(){ try{}finally{ if(a) return\nelse b() } }"),("clean","function f(){ try{}finally{ class A { m(){ return 1; } } } }"),("clean","function f(){ try{}finally{ class A { static { for(;;) break; } get x(){return 1;} } } }"),
("jump","function f(){ try{}finally{ const {a=()=>1}=b; return 1 } }"),("jump","async()=>{ try{}finally{ await x; return; } }"),("clean","function f(){try{}finally{ x.break; x?.return; } }"),("jump","function f(){ try {} finally /* c */ { return 1; } }"),
("jump","function f(){ try{}finally{ a / b; return 1 / 2; } }"),("clean","function f(){ try{}finally{ xs.forEach(async function* g(x){ return 1; }); } }")]
for want,s in T:
    got=n.js_seams(s,"x"); print("ok  " if bool(got)==(want=="jump") else "DIFF",want,repr(s),got)
