// The card's comfort slider markup (heatpump-optimizer-card.js:18138) given a day comfort the settings accept.
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  for (const v of [24, 25, 26]) { await p.setContent(`<input type="range" class="wi-temp" min="16" max="24" step="0.1" value="${v}">`);
    console.log(`configured ${v} -> slider holds ${await p.$eval('input', e => e.value)}`); } await b.close(); })();
