"""D6 harness: docs/CONTRIBUTING.md 'Body.' rule vs tools/policy/policy_lint.mjs --pr-body.
Run from the worktree root:  python3 <this>
Metric: number of PULL_REQUEST_TEMPLATE.md '## ' headings that the doc says may be
'content or n/a: <reason>' (i.e. not in the doc's 'except' list) and for which
policy_lint --pr-body refuses a body that writes exactly 'n/a: <reason>' there.
Key: headings named in policy_lint's error messages (production output).
Null control: the same body run with every heading the doc exempts filled in -> headings like
'Mutation proof' written as n/a are accepted (they are not counted)."""
import re, subprocess, tempfile, os, json
doc = open('docs/CONTRIBUTING.md', encoding='utf-8').read()
m = re.search(r'\*\*Body\.\*\*(.*?)(?:\n- \*\*|\n\n)', doc, re.S)
rule = ' '.join(m.group(1).split())
exc_part = rule.split('except', 1)[1] if 'except' in rule else ''
exempt = set(re.findall(r'`## ([^`]+)`', exc_part))
heads = re.findall(r'^## (.+?)\s*$', open('.github/PULL_REQUEST_TEMPLATE.md', encoding='utf-8').read(), re.M)
sha = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
filled = {'Head': sha, 'Contribution licence': '- [x] I license this under the MIT licence (LICENSE)\nThird-party: none'}
body = []
for h in heads:
    body.append(f'## {h}\n\n' + (filled.get(h, 'content') if h in exempt else 'n/a: not applicable to this change') + '\n')
d = tempfile.mkdtemp()
bp = os.path.join(d, 'body.md'); open(bp, 'w').write('\n'.join(body))
pp = os.path.join(d, 'paths'); open(pp, 'w').write('custom_components/heatpump_optimizer/const.py\n')
r = subprocess.run(['node', 'tools/policy/policy_lint.mjs', '--pr-body', bp, '--head', sha, '--base', sha,
                    '--title', 'fix: x', '--paths-file', pp], capture_output=True, text=True)
out = r.stdout + r.stderr
bad = [h for h in heads if h not in exempt and re.search(r'## ' + re.escape(h) + r'`', out)]
print('doc exempts:', sorted(exempt))
print('template headings:', heads)
print('refused although the doc admits n/a:', bad)
print("LINT:", out[-1500:])
print(f'RESULT mismatches={len(bad)}')
