// census_card.js <old tree> <new tree> <label>: the same census over the card (www/*.js), by TypeScript's syntax tree.
const ts=require("typescript"),fs=require("fs"),path=require("path");const [,,O,N,L]=process.argv;const D="custom_components/heatpump_optimizer/www";
function scan(root){const out=new Map();for(const f of fs.readdirSync(path.join(root,D)).filter(x=>x.endsWith(".js")).sort()){
 const src=fs.readFileSync(path.join(root,D,f),"utf8"),sf=ts.createSourceFile(f,src,ts.ScriptTarget.Latest,true);
 const norm=n=>n.getText(sf).replace(/\s+/g," ");const ln=p=>sf.getLineAndCharacterOfPosition(p).line+1;
 const add=(k,key,n,q)=>{const id=k+"\u0000"+key;if(!out.has(id))out.set(id,[]);out.get(id).push([k,"www/"+f,`${ln(n.getStart(sf))}-${ln(n.end)}`,q.join(".")||"<module>",norm(n).slice(0,300)]);};
 const isBool=n=>ts.isBinaryExpression(n)&&["&&","||","??"].includes(ts.tokenToString(n.operatorToken.kind));
 (function walk(n,q,inc){let t=null,qq=q,ic=inc;
  if((ts.isFunctionDeclaration(n)||ts.isMethodDeclaration(n)||ts.isGetAccessor(n)||ts.isSetAccessor(n)||ts.isClassDeclaration(n))&&n.name){qq=[...q,n.name.getText(sf)];add(ts.isClassDeclaration(n)?"class":"def",n.name.getText(sf),n,qq);ic=false;}
  else if(ts.isVariableDeclaration(n)&&ts.isIdentifier(n.name)){const fn=n.initializer&&(ts.isArrowFunction(n.initializer)||ts.isFunctionExpression(n.initializer));
   if(fn){qq=[...q,n.name.text];add("def",n.name.text,n,qq);ic=false;}else if(n.parent.parent.parent===sf)add("const",n.name.text,n,qq);}
  if(ts.isIfStatement(n)||ts.isWhileStatement(n)||ts.isDoStatement(n))t=n.expression;else if(ts.isConditionalExpression(n)||ts.isForStatement(n))t=n.condition;else if(ts.isCaseClause(n))t=n.expression;
  if(t)add("cond",norm(t),t,qq);
  if(isBool(n)&&!ic){let p=n.parent,test=(ts.isIfStatement(p)||ts.isWhileStatement(p)||ts.isDoStatement(p))&&p.expression===n||(ts.isConditionalExpression(p)||ts.isForStatement(p))&&p.condition===n;if(!test)add("bool",norm(n),n,qq);ic=true;}
  ts.forEachChild(n,c=>walk(c,qq,ic||c===t));})(sf,[],false);}
 return out;}
const o=scan(O),n=scan(N);let rows=[];
for(const [k,sites] of n){const was=o.get(k)||[],extra=sites.length-was.length;if(extra<=0)continue;const b=was.map(s=>s[3]);const fresh=sites.filter(s=>{const i=b.indexOf(s[3]);if(i>=0){b.splice(i,1);return false}return true});rows.push(...(fresh.length?fresh:sites).slice(0,extra));}
rows.sort((a,b)=>parseInt(a[2])-parseInt(b[2]));rows.forEach((r,i)=>console.log([`${L}-${String(i+1).padStart(3,"0")}`,...r].join("\t")));
const c={};rows.forEach(r=>c[r[0]]=(c[r[0]]||0)+1);console.error("RESULT",L,JSON.stringify(c),"total",rows.length);
