import { S } from './strings.mjs';
const U = t => ['°C','kWh','kW','%','COP','€','SEK','°'].map(u=>u+':'+t.split(u).length).join(' ');
let n=0;
for (const lang of Object.keys(S)) { if (lang==='en') continue;
 for (const k of Object.keys(S.en)) { if (U(S.en[k])!==U(S[lang][k])) { n++; console.log(lang,k,'|',S.en[k],'|',S[lang][k]); } } }
console.log('RESULT unit_mismatch='+n);
