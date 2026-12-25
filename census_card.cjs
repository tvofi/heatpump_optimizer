// census_card.cjs <base card> <head card>: the same census as census.py, over the card's syntax tree (acorn).
const fs=require('fs');const acorn=require(process.env.ACORN||'acorn');
const [b,h]=process.argv.slice(2).map(f=>fs.readFileSync(f,'utf8'));
function items(src){const out=[];const T=n=>src.slice(n.start,n.end).replace(/\s+/g,' ');
 const L=n=>n.loc.start.line, N=n=>`${n.loc.end.line-n.loc.start.line+1} lines`;
 const kn=k=>k?(k.name||k.value||T(k)):'?';
 const add=(k,q,n,t)=>out.push([k,q,L(n),t]);
 (function walk(n,q,top,intest){ if(!n||typeof n!=='object')return; if(Array.isArray(n)){n.forEach(c=>walk(c,q,top,intest));return;} if(!n.type)return;
  let q2=q,t2=false; const j=s=>q?q+'.'+s:s;
  if(n.type==='Program'||n.type==='ExportNamedDeclaration')t2=top;
  if(n.type==='FunctionDeclaration'){q2=j(kn(n.id));add('def',q2,n,N(n));}
  else if(n.type==='ClassDeclaration'){q2=j(kn(n.id));add('class',q2,n,N(n));}
  else if(n.type==='MethodDefinition'){q2=j((n.kind==='get'||n.kind==='set'?n.kind+' ':'')+kn(n.key));add('def',q2,n,N(n));}
  else if(n.type==='VariableDeclarator'&&n.init){const f=/Function/.test(n.init.type);if(f){q2=j(T(n.id));add('def',q2,n,N(n));}else if(top){q2=T(n.id);add('const',q2,n,T(n.init));}}
  if(n.type==='VariableDeclaration')t2=top;
  if(n.type==='IfStatement'||n.type==='ConditionalExpression'||n.type==='WhileStatement'||n.type==='DoWhileStatement')add('cond',q2,n,T(n.test));
  else if(n.type==='SwitchCase'&&n.test)add('cond',q2,n,'case '+T(n.test));
  else if(n.type==='CatchClause')add('cond',q2,n,'catch');
  else if(n.type==='LogicalExpression'&&!intest)add('cond',q2,n,'bool '+T(n));
  for(const k in n){if(k==='loc'||k==='start'||k==='end'||k==='type')continue;const c=n[k];if(c&&typeof c==='object')
   walk(c,q2,t2,intest&&n.type!=='ArrowFunctionExpression'||n.type==='LogicalExpression'||(k==='test'));}
 })(acorn.parse(src,{ecmaVersion:'latest',sourceType:'module',locations:true}),'',true,false);return out;}
const B=items(b),H=items(h);const cnt=(a)=>{const m=new Map();for(const x of a)m.set(x,(m.get(x)||0)+1);return m;};
const bn=new Set(B.filter(x=>x[0]!=='cond').map(x=>x[0]+x[1])),last=new Set(B.filter(x=>x[0]==='def').map(x=>x[1].split('.').pop()));
const bc=new Map(B.filter(x=>x[0]==='const').map(x=>[x[1],x[3]]));const pool=cnt(B.filter(x=>x[0]==='cond').map(x=>x[3]));
const local=cnt(B.filter(x=>x[0]==='cond').map(x=>x[1]+'\0'+x[3]));
let i=0;const pr=(k,s,x)=>console.log([`J${String(++i).padStart(4,'0')}`,k,s,'card.js',x[2],x[1],x[3].slice(0,400)].join('\t'));
// same place first, so that only the surplus over the whole file is an addition
const rest=[];for(const x of H){if(x[0]!=='cond'){rest.push(x);continue;}const k=x[1]+'\0'+x[3];if(local.get(k)>0){local.set(k,local.get(k)-1);pool.set(x[3],pool.get(x[3])-1);}else rest.push(x);}
for(const x of rest){if(x[0]==='cond'){if((pool.get(x[3])||0)>0){pool.set(x[3],pool.get(x[3])-1);pr('cond','moved',x);}else pr('cond','added',x);}
 else if(x[0]==='const'){if(!bn.has('const'+x[1]))pr('const','added',x);else if(bc.get(x[1])!==x[3])pr('const','widened',x);}
 else if(!bn.has(x[0]+x[1]))pr(x[0],last.has(x[1].split('.').pop())?'moved':'added',x);}
