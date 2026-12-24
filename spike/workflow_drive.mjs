import fs from 'node:fs'
const [,, file, argsJ, ansJ] = process.argv
const src = fs.readFileSync(file,'utf8').replace(/^export const meta = \{[\s\S]*?\n\}\n/m,'')
const ans = JSON.parse(ansJ), calls=[]
const agent = async (p,o={}) => { const l=o.label??''; calls.push(l); for (const k in ans) if (l.startsWith(k)) return ans[k]; return null }
const parallel = (fs)=>Promise.all(fs.map(f=>f()))
const pipeline = async (items,...st)=>Promise.all(items.map(async i=>{let v=i;for(const s of st)v=await s(v,i);return v}))
try { const r = await new Function('agent','log','phase','parallel','pipeline','args',`return (async()=>{${src}\n})()`)(agent,()=>{},()=>{},parallel,pipeline,JSON.parse(argsJ)); console.log('calls',calls.length,JSON.stringify(calls),'ret',JSON.stringify(r)?.slice(0,120)) } catch(e){ console.log('threw',e.message,'calls',calls.length) }
