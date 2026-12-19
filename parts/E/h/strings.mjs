import fs from 'fs';
const root = process.env.ROOT || '/home/user/wt';
const src = fs.readFileSync(root + '/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js', 'utf8');
const a = src.indexOf('const STRINGS = {');
const b = src.indexOf('\n};\n', a);
const S = (new Function(src.slice(a, b + 3) + '\nreturn STRINGS;'))();
export { S, src };
