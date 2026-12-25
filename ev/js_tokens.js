const a=require('internal/deps/acorn/acorn/dist/acorn');const {execFileSync:x}=require('child_process');
const t=r=>{const s=x('git',['show',r+':.claude/workflows/web-fix-wave.js'],{maxBuffer:1e8}).toString();return [...a.tokenizer(s,{ecmaVersion:'latest',sourceType:'module',allowReturnOutsideFunction:true})].map(k=>k.type.label+'|'+(k.value&&k.value.source||k.value))};
const [p,q]=['3ed506859c','ad26e30f7e'].map(t);console.log('js tokens',p.length,q.length,'same',JSON.stringify(p)===JSON.stringify(q));
