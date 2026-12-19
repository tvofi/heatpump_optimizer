import { S, src } from './strings.mjs';
const ph = t => [...t.matchAll(/\{(\w+)\}/g)].map(m=>m[1]).sort().join(',');
const nums = t => [...t.replace(/\{\w+\}/g,'').matchAll(/\d+(?:[.,]\d+)?/g)].map(m=>m[0].replace(',','.')).sort().join(',');
let phm=0, nm=0, miss=0, extra=0;
for (const lang of Object.keys(S)) { if (lang==='en') continue;
  for (const k of Object.keys(S.en)) {
    const e=S.en[k], t=S[lang][k];
    if (t===undefined) { miss++; console.log('MISSING',lang,k); continue; }
    if (ph(e)!==ph(t)) { phm++; console.log('PH',lang,k,JSON.stringify(e),JSON.stringify(t)); }
    if (nums(e)!==nums(t)) { nm++; console.log('NUM',lang,k,JSON.stringify(e),'|',JSON.stringify(t)); }
  }
  for (const k of Object.keys(S[lang])) if (!(k in S.en)) { extra++; console.log('EXTRA',lang,k); }
}
console.log(`RESULT ph_mismatch=${phm} num_mismatch=${nm} missing=${miss} extra=${extra} keys_en=${Object.keys(S.en).length}`);
