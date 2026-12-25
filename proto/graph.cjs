// graph.cjs <card.js> <out.json>: top-level statements, their names, line ranges and the top-level names each uses (scope-aware)
const fs=require('fs');const acorn=require('internal/deps/acorn/acorn/dist/acorn');
const src=fs.readFileSync(process.argv[2],'utf8');
const ast=acorn.parse(src,{ecmaVersion:2022,sourceType:'script',locations:true});
const pat=(p,o=[])=>{if(!p)return o;switch(p.type){case'Identifier':o.push(p.name);break;case'ObjectPattern':p.properties.forEach(q=>pat(q.type==='RestElement'?q.argument:q.value,o));break;case'ArrayPattern':p.elements.forEach(q=>pat(q,o));break;case'AssignmentPattern':pat(p.left,o);break;case'RestElement':pat(p.argument,o);}return o;};
const top=[];const owner=new Map();
for(const s of ast.body){const n=[];if(s.type==='VariableDeclaration')s.declarations.forEach(d=>pat(d.id,n));else if(s.id)n.push(s.id.name);top.push({s,names:n});n.forEach(x=>owner.set(x,top.length-1));}
// free uses with a scope stack
function uses(root){const out=new Map();const scopes=[];const isTop=n=>owner.has(n);
 const declare=(n)=>scopes[scopes.length-1].add(n);
 const hoist=(b,set)=>{(b||[]).forEach(s=>{if(s.type==='FunctionDeclaration'||s.type==='ClassDeclaration')set.add(s.id.name);else if(s.type==='VariableDeclaration')s.declarations.forEach(d=>pat(d.id).forEach(x=>set.add(x)));});};
 const hit=(n,write,deferred)=>{if(isTop(n)&&!scopes.some(s=>s.has(n))){const k=out.get(n)||{n:0,w:false,now:false};k.n++;k.w=k.w||write;k.now=k.now||!deferred;out.set(n,k);}};
 let depth=0;
 function v(n,ctx){if(!n||typeof n.type!=='string')return;
  switch(n.type){
   case'Identifier':hit(n.name,false,depth>0);return;
   case'MemberExpression':v(n.object);if(n.computed)v(n.property);return;
   case'Property':if(n.computed)v(n.key);v(n.value);return;
   case'MethodDefinition':case'PropertyDefinition':if(n.computed)v(n.key);if(n.type==='PropertyDefinition'){depth++;v(n.value);depth--;}else v(n.value);return;
   case'LabeledStatement':v(n.body);return;case'BreakStatement':case'ContinueStatement':return;
   case'AssignmentExpression':if(n.left.type==='Identifier')hit(n.left.name,true,depth>0);else v(n.left);v(n.right);return;
   case'UpdateExpression':if(n.argument.type==='Identifier')hit(n.argument.name,true,depth>0);else v(n.argument);return;
   case'FunctionDeclaration':case'FunctionExpression':case'ArrowFunctionExpression':{const s=new Set();n.params.forEach(p=>pat(p,[]).forEach(x=>s.add(x)));if(n.type==='FunctionExpression'&&n.id)s.add(n.id.name);if(n.body.type==='BlockStatement')hoist(n.body.body,s);scopes.push(s);depth++;n.params.forEach(p=>pv(p));if(n.body.type==='BlockStatement')n.body.body.forEach(x=>v(x));else v(n.body);depth--;scopes.pop();return;}
   case'BlockStatement':{const s=new Set();hoist(n.body,s);scopes.push(s);n.body.forEach(x=>v(x));scopes.pop();return;}
   case'ForStatement':case'ForOfStatement':case'ForInStatement':{const s=new Set();const d=n.init||n.left;if(d&&d.type==='VariableDeclaration')hoist([d],s);scopes.push(s);for(const k of['init','left','right','test','update','body'])v(n[k]);scopes.pop();return;}
   case'CatchClause':{const s=new Set(pat(n.param,[]));scopes.push(s);v(n.body);scopes.pop();return;}
   case'SwitchStatement':{const s=new Set();n.cases.forEach(c=>hoist(c.consequent,s));v(n.discriminant);scopes.push(s);n.cases.forEach(c=>{v(c.test);c.consequent.forEach(x=>v(x));});scopes.pop();return;}
   case'VariableDeclaration':n.declarations.forEach(d=>{pv(d.id);v(d.init);});return;
   case'ClassDeclaration':case'ClassExpression':v(n.superClass);n.body.body.forEach(x=>v(x));return;
   default:for(const k in n){if(k==='loc'||k==='type')continue;const c=n[k];if(Array.isArray(c))c.forEach(x=>v(x));else if(c&&typeof c==='object')v(c);}
  }}
 function pv(p){if(!p)return;switch(p.type){case'AssignmentPattern':pv(p.left);v(p.right);break;case'ObjectPattern':p.properties.forEach(q=>{if(q.type!=='RestElement'){if(q.computed)v(q.key);pv(q.value);}});break;case'ArrayPattern':p.elements.forEach(pv);break;}}
 v(root);return out;}
const lines=src.split('\n');
// leading comment and blank lines belong to the statement below them
let prev=1;const res=top.map(({s,names},i)=>{const u=uses(s);names.forEach(n=>u.delete(n));const r={i,names,type:s.type,from:prev,start:s.loc.start.line,to:s.loc.end.line,uses:Object.fromEntries(u)};prev=s.loc.end.line+1;return r;});
fs.writeFileSync(process.argv[3],JSON.stringify(res));console.log('statements',res.length,'names',owner.size,'lines',lines.length);
