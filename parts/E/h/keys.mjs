import { S, src } from './strings.mjs';
const body = src.slice(src.indexOf('\n};\n', src.indexOf('const STRINGS = {')));
const lit = new Set([...body.matchAll(/\bL\(\s*["'`]([\w.]+)["'`]/g)].map(m=>m[1]));
const allq = new Set([...body.matchAll(/["'`]([a-z_]+\.[\w.]+)["'`]/g)].map(m=>m[1]));
const tmpl = [...body.matchAll(/["'`]([a-z_]+\.[\w]*)\$\{/g)].map(m=>m[1]);
const conc = [...body.matchAll(/["']([a-z_]+\.[\w]*_)["']\s*\+/g)].map(m=>m[1]);
const prefixes=[...new Set([...tmpl,...conc])];
console.log('prefixes',prefixes.join(' '));
let missing=0; for (const k of lit) if (!(k in S.en)) {missing++; console.log('MISSING_KEY',k);}
let unused=0; for (const k of Object.keys(S.en)) if (!allq.has(k) && !prefixes.some(p=>k.startsWith(p))) {unused++; console.log('UNREF',k);}
console.log(`RESULT literal_keys=${lit.size} missing=${missing} unref=${unused}`);
