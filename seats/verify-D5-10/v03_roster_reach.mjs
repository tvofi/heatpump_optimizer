// v03_roster_reach.mjs: which rosters does the default selection of brief_lint reach?  Run from the baseline root: node $HOME/verify-D5-10/v03_roster_reach.mjs
// Metric: dev/programme/rosters/*-groups.json files whose path is among the files the no-argument selection yields (directory scan only, regex taken from the production source).
import fs from 'node:fs';
const s=fs.readFileSync('tools/policy/brief_lint.mjs','utf8');
for (const re of [/^.*ROSTER_FILE_RE.*$/gm,/^.*ROSTERS_DIR.*$/gm,/^.*defaultRun.*$/gm,/^.*workflowFiles.*$/gm]) for (const m of s.match(re)||[]) console.log('SRC',m.trim().slice(0,220));
const live=fs.readdirSync('dev/programme/rosters').filter(f=>/groups\.json$/.test(f)), wf=fs.readdirSync('.claude/workflows');
console.log('live',live,'workflows groups',wf.filter(f=>/groups/.test(f)));
console.log(`RESULT unreached_rosters=${live.filter(f=>!wf.includes(f)).length} files`);
