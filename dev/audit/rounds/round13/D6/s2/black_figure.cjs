// Share of near-black pixels of each hydronic figure as a browser paints it.
// Metric: near-black pixels / all pixels, percent, of docs/img/model/hydronic-*.svg drawn at 720 px wide.
// Run: node dev/audit/rounds/round13/D6/s2/black_figure.cjs [--fix]   (--fix: single-buffer with the two-tank figure's <style>, in memory)
// Expected: single-buffer above 50, the other two below 5; with --fix single-buffer below 5. ±1. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. linux x86_64.
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const dir = 'docs/img/model/hydronic-';
  const style = fs.readFileSync(dir + 'two-tank.svg', 'utf8').match(/<style>[\s\S]*?<\/style>/)[0];
  for (const f of ['single-buffer', 'two-tank', 'coil']) {
    let s = fs.readFileSync(dir + f + '.svg', 'utf8');
    const used = new Set([...s.matchAll(/class="([^"]+)"/g)].flatMap(m => m[1].split(/\s+/))), css = s.match(/<style>([\s\S]*?)<\/style>/)[1];
    const undef = [...used].filter(c => !css.includes('.' + c)).length;
    if (process.argv.includes('--fix') && f === 'single-buffer') s = s.replace(/<style>[\s\S]*?<\/style>/, () => style);
    const share = await p.evaluate(async src => { const i = new Image(); i.src = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(src))); await i.decode();
      const c = document.createElement('canvas'); c.width = 720; c.height = 400; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 720, 400); g.drawImage(i, 0, 0, 720, 400);
      const d = g.getImageData(0, 0, 720, 400).data; let n = 0; for (let k = 0; k < d.length; k += 4) if (d[k] < 30 && d[k + 1] < 30 && d[k + 2] < 30) n++; return 100 * n / (d.length / 4); }, s);
    console.log(`RESULT black_${f}=${share.toFixed(1)} percent`); console.log(`RESULT classes_without_rule_${f}=${undef} of ${used.size}`);
  }
  await b.close();
})();
