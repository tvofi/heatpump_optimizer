// r12_process_view_score.mjs <tree> <cells.json> <base card> <card>...: the process view of every plant cell, one line of measures per card.
// cells.json is `python3 tests/plant_cells.py` (PYTHONPATH=tests/hastub). Checks are tests/card.mjs's own functions, read out of that file.
// hard: cells with pipe on pipe, pipe through a part, slanted pipe, label or text on a pipe, a cut or too wide drawing, in six languages.
// conv: two pipes at one port or five at one tee. near8, near6: cells with two pipes side by side closer than 8 or 6 px.
// wall: cells with an upright pipe on a tank's side wall.
// cross, len, bends, area: sums over the cells. changed: cells drawn unlike the first card. Null: give the same card twice, changed is 0.
import fs from "fs"; import vm from "vm"; import path from "path"; import { pathToFileURL } from "url";
const [tree, cf, ...cards] = process.argv.slice(2); const abs = cards.map((c) => path.resolve(c)), cfa = path.resolve(cf); process.chdir(tree); console.info = () => {};
const { makeCardContext } = await import(pathToFileURL(path.resolve("tests/card_rig.mjs")).href);
const T = fs.readFileSync("tests/card.mjs", "utf8");
const grab = (n) => { const a = T.indexOf(`  const ${n} = (`), b = T.indexOf("\n  };", a); return T.slice(a, b + 5); };
const H = new Function(`${["pvCollinear", "pvBoxHits", "pvTopoBad", "pvSample", "pvC1"].map(grab).join("\n")}; return {pvTopoBad, pvC1};`)();
const cells = []; const seen = new Map();
for (const c of JSON.parse(fs.readFileSync(cfa))) { const k = JSON.stringify([c.setup_topology.plant, c.setup_topology.edges]); if (seen.has(k)) seen.get(k).n++; else { const e = { topo: c.setup_topology, label: c.label, n: 1 }; seen.set(k, e); cells.push(e); } }
const alongWall=(g)=>+Object.values(g.paths).some((p)=>p.slice(1).some((b,i)=>{ const a=p[i]; return a[0]===b[0]&&Object.values(g.boxes).some((x)=>/tank/.test(x.id)&&Math.min(Math.abs(a[0]-x.x),Math.abs(a[0]-x.x-x.w))<4&&Math.min(Math.max(a[1],b[1]),x.y+x.h)-Math.max(Math.min(a[1],b[1]),x.y)>4); }));
const near=(g,min)=>{ const P=[]; for(const [id,p] of Object.entries(g.paths)) for(let k=1;k<p.length;k++) P.push([id,p[k-1],p[k]]); const out=[]; P.forEach(([i,a,b],q)=>{ for(const [j,c,d] of P.slice(q+1)){ if(i===j) continue; for(const [m,n] of [[0,1],[1,0]]) if(a[n]===b[n]&&c[n]===d[n]&&a[m]!==b[m]&&c[m]!==d[m]){ const gap=Math.abs(a[n]-c[n]); const ov=Math.min(Math.max(a[m],b[m]),Math.max(c[m],d[m]))-Math.max(Math.min(a[m],b[m]),Math.min(c[m],d[m])); if(gap>0&&gap<min&&ov>8) out.push([i,j,gap,ov]); } } }); return out; };
const r2=(c,net,g,svg)=>{ const out=[]; const texts=[...svg.matchAll(/<text([^>]*)>([^<]+)</g)].map((m)=>{ const attrs=m[1],txt=m[2]; const x=parseFloat((/x="([-\d.]+)"/.exec(attrs)||[0,0])[1]), y=parseFloat((/y="([-\d.]+)"/.exec(attrs)||[0,0])[1]); const anc=(/text-anchor="(\w+)"/.exec(attrs)||[0,"start"])[1]; const ce=/dominant-baseline="central"/.test(attrs); const w=txt.length*6,h=11; const x0=anc==="middle"?x-w/2:anc==="end"?x-w:x; const y0=ce?y-h/2:y-h; return {txt,x0,y0,x1:x0+w,y1:y0+h}; });
 for(const s of net.segments){ const p=g.paths[s.id]||[]; for(let i=1;i<p.length;i++){ const [a,b]=[p[i-1],p[i]]; const H=Math.abs(a[1]-b[1])<1e-6; for(const t of texts){ const hit=H? a[1]>t.y0-2&&a[1]<t.y1+2&&Math.min(Math.max(a[0],b[0]),t.x1+2)>Math.max(Math.min(a[0],b[0]),t.x0-2) : a[0]>t.x0-2&&a[0]<t.x1+2&&Math.min(Math.max(a[1],b[1]),t.y1+2)>Math.max(Math.min(a[1],b[1]),t.y0-2); if(hit) out.push(`text ${t.txt} x ${s.from}->${s.to}`);} } } return out; };
let base = null;
for (const file of abs) { const rig = makeCardContext(), ctx = rig.ctx || rig.context; vm.runInContext(fs.readFileSync(file, "utf8"), ctx); const f = (n) => vm.runInContext(n, ctx);
  const net = f("processNetwork"), geom = f("processGeometry"); let wall = 0, near8 = 0, near6 = 0, hard = 0, conv = 0, cross = 0, changed = 0, len = 0, bends = 0, area = 0; const kinds = {}, ex = {}, worse = {}; const hs = [];
  cells.forEach((c, i) => { let x = 0; const bads = new Set(); let h = "";
    for (const lang of ["en","de","sv","fi","nb","da"]) { vm.runInContext(`setLanguage("${lang}")`, ctx); try { const n = net(c.topo.plant), g = geom(c.topo.plant, n);
      [...H.pvTopoBad(c.topo.plant, n, g), ...H.pvC1(c.topo, n, g)].forEach((b) => bads.add(b));
      if (Math.max(...g.labels.map((l) => l.x + l.w)) > g.width) bads.add("cut right"); if (Math.min(...g.labels.map((l) => l.x)) < 0) bads.add("cut left");
      if (Object.values(g.paths).flat(2).some((v) => !Number.isFinite(v))) bads.add("nan");
      if (g.width > 1180) bads.add("wide "+Math.round(g.width)); if (lang === "en") { r2(c, n, g, f("processViewHtml")(c.topo, {}, {})).forEach((b) => bads.add(b)); x = g.crossings.length; h = JSON.stringify([g.paths, g.boxes, g.labels, g.width]); wall += alongWall(g) * c.n; near8 += (near(g,8).length>0)*c.n; near6 += (near(g,6).length>0)*c.n; area += g.width * g.height * c.n; for (const p of Object.values(g.paths)) { bends += (p.length - 2) * c.n; for (let k = 1; k < p.length; k++) len += (Math.abs(p[k][0] - p[k - 1][0]) + Math.abs(p[k][1] - p[k - 1][1])) * c.n; } }
    } catch (e) { bads.add(`throw ${e.message}`); } }
    hs.push([h, x]); const isC = (b) => /^(fanInOut|jdeg|deg )/.test(b); if ([...bads].some((b) => !isC(b))) hard += c.n; if ([...bads].some(isC)) conv += c.n; cross += x * c.n;
    for (const b of bads) { const k = b.split(/[ =]/)[0]; kinds[k] = (kinds[k] || 0) + c.n; (ex[k] = ex[k] || []).push(`${c.label}: ${b}`); }
    if (base) { if (base[i][0] !== h) changed += c.n; if (x > base[i][1]) worse[c.topo.layout] = (worse[c.topo.layout] || 0) + c.n; } });
  if (!base) base = hs; console.log(path.basename(file), JSON.stringify({ plants: cells.length, hard, conv, wall, near8, near6, cross, changed, moreCross: worse, len: Math.round(len), bends, area: Math.round(area / 1e3), kinds }));
  if (process.env.EX) for (const [k, v] of Object.entries(ex)) console.log("  ", k, v.length, "\n     ", v.slice(0, +process.env.EX).join("\n      ")); }
