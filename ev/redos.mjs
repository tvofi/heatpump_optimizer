// usage: node redos.mjs <policy_lint.mjs> <unit> ; one shape per process
const {attributionClasses:f}=await import(process.argv[2]); const u=process.argv[3], p="Co-Authored-"+"By:"
for (const n of [1000,2000,4000,8000,20000,60000]){const t=p+u.repeat(Math.ceil(n/u.length)).slice(0,n);const s=performance.now();const g=f(t);console.log(JSON.stringify(u),n,(performance.now()-s).toFixed(1)+'ms',g.join())}
