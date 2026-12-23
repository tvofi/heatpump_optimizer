const {attributionClasses:f}=await import(process.argv[2]); const p="Co-Authored-"+"By:"; const o=[]
for (const [l,w,s] of [["spaces"," ",""],["tabs","\t",""],["spaces+email"," ","a@b.com"]]){const t=performance.now();f(p+w.repeat(20000)+s);o.push(l+' '+(performance.now()-t).toFixed(1))}
console.log(o.join(' | '))
