// card_shot.cjs <card.js> <topos.json> <plandata.json> <outdir> : the real card in Chromium, setup page, light and dark, desktop and phone width
const { chromium } = require('playwright'); const fs = require('fs');
(async () => { const [card, topos, plan, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const T = JSON.parse(fs.readFileSync(topos)), P = JSON.parse(fs.readFileSync(plan)); const rig = await import(process.cwd() + '/tests/card_rig.mjs');
  const states = rig.planStates(P); const b = await chromium.launch();
  for (const dark of [0, 1]) for (const w of [1100, 390]) { const p = await b.newPage({ viewport: { width: w, height: 1400 }, deviceScaleFactor: 2 }); const err = []; p.on('pageerror', e => err.push(e.message));
    await p.setContent(`<style>body{margin:0;background:${dark ? '#111' : '#fafafa'};--primary-text-color:${dark ? '#e1e1e1' : '#212121'};--secondary-text-color:${dark ? '#9b9b9b' : '#727272'};--card-background-color:${dark ? '#1c1c1c' : '#fff'};--ha-card-background:${dark ? '#1c1c1c' : '#fff'};--divider-color:${dark ? '#333' : '#e0e0e0'};--primary-color:#03a9f4;font-family:Roboto,sans-serif}</style>`);
    await p.addScriptTag({ content: fs.readFileSync(card, 'utf8') });
    for (const k of Object.keys(T)) { const r = await p.evaluate(([st, topo, sp]) => { document.querySelectorAll('heatpump-optimizer-card').forEach(e => e.remove()); const s = JSON.parse(JSON.stringify(st)); s[sp].attributes.setup_topology = topo;
        s['sensor.livingroom'] = { state: '21.3', attributes: { unit_of_measurement: '°C' } }; s['sensor.top'] = { state: '52.0', attributes: { unit_of_measurement: '°C' } }; s['sensor.low'] = { state: '33.0', attributes: { unit_of_measurement: '°C' } }; s['sensor.l'] = { state: '20.6', attributes: { unit_of_measurement: '°C' } };
        const c = document.createElement('heatpump-optimizer-card'); c.setConfig({ type: 'custom:heatpump-optimizer-card' }); document.body.append(c); c.hass = { states: s, language: 'en' }; c._onCardClick({}); c.dialog.page = 'setup'; c._render();
        const v = c.shadowRoot.querySelector('.setup-svg'); if (!v) return 'no svg'; const vb = v.getBoundingClientRect(); const bad = [...v.querySelectorAll('text')].filter(t => { const q = t.getBoundingClientRect(); return q.width && (q.right > vb.right + 1 || q.left < vb.left - 1); }).map(t => t.textContent);
        return { edges: [...v.querySelectorAll('[data-edge]')].map(e => e.dataset.edge), texts: [...v.querySelectorAll('text')].map(t => t.textContent.trim()).filter(Boolean).join(' | '), outside: bad }; }, [states, T[k], rig.DEFAULT_SPACE]);
      if (!dark && w > 1000) console.log(k, JSON.stringify(r)); const h = await p.$('heatpump-optimizer-card >> .setup-svg'); if (h) await h.screenshot({ path: `${out}/${k}-${dark ? 'dark' : 'light'}-${w}.png` }); }
    if (err.length) console.log('errors', err.slice(0, 3)); await p.close(); } await b.close(); })();
