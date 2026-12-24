const {chromium}=require("playwright");(async()=>{const b=await chromium.launch();const p=await b.newPage();const errs=[];p.on("pageerror",e=>errs.push(e.message));
await p.setContent("<body></body>");await p.addScriptTag({path:process.argv[2]}).catch(e=>errs.push(String(e).slice(0,150)));await p.waitForTimeout(300);
console.log("addScriptTag(path):",await p.evaluate(()=>!!customElements.get("heatpump-optimizer-card")),errs);
errs.length=0;const fs=require("fs"),path=require("path");let seen=[];
await p.route("http://ha.test/**",r=>{const u=new URL(r.request().url());seen.push(u.pathname+u.search);if(u.pathname==="/")return r.fulfill({contentType:"text/html",body:"<body></body>"});
 let t=fs.readFileSync(path.join(path.dirname(process.argv[2]),path.basename(u.pathname)),"utf8");if(process.argv[3]&&u.pathname.includes("rules"))t=t.replace("export const hasNoState","const hasNoState");return r.fulfill({contentType:"text/javascript",body:t})});
await p.goto("http://ha.test/");await p.addScriptTag({url:"/heatpump-optimizer-card.js?v=11.0.7",type:"module"}).catch(e=>errs.push(String(e).slice(0,100)));await p.waitForTimeout(500);
console.log(process.argv[3]?"module, older sibling cached:":"module, matching sibling:",await p.evaluate(()=>!!customElements.get("heatpump-optimizer-card")),errs,seen);await b.close()})()
