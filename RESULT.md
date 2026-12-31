Trial: prepare READY 3 of 4, done

# trial-r13-prepare result

Baseline a639bc9d88b98c987119ad7bdfc177822b78a46e; scripts at db5b0de315bba364c07cb3f588231c2b21533df3. Each box ran in its own HOME and full clone (h-<box>/repo) with the baseline checked out. Script unchanged.

## Step 1 and 2: prepare and status

| box | prepare rc | prepare s | status after | warm rc / s |
|---|---|---|---|---|
| B14 | 0 | 44 | ready | 0 / 367 |
| B9 | 1 | 45 | BLOCKED at browser | 0 / 440 (browser still rc=1, 5 s) |
| B7 | 0 | 49 | ready, d14 rc=0 in 285 s | 0 / 395 |
| B11 | 0 | 48 | ready | 0 / 318 |

counts ended rc=0 on all four; d14 ended rc=0 on B7 (B14, B9, B11 show no d14 run).

## B9 failed part (browser), last 15 lines of its log

```
BLOCKED failed: browser rotation_ok=true scopes_ok=true scopes_rc=0 seconds=45 beside:warm counts
-- browser
║                                                            ║
║     npx playwright install                                 ║
║                                                            ║
║ <3 Playwright Team                                         ║
╚════════════════════════════════════════════════════════════╝
```

The browser step runs 'npx playwright install'; the agent proxy refused cdn.playwright.dev (HTTP 403), so the browser download cannot complete in this environment. The pre-installed Chromium was not used by the script.

## Step 3

B14 clone: git status --short is empty. Worktree audit-r13-D3-s1 is at 89bd84e9d6 (detached), git log -2: 89bd84e9d6 round 13 seat base; a639bc9d88 Trial baseline.

## Step 4: reachability (curl, 20 s limit)

| URL | result |
|---|---|
| contributors.home-assistant.io/core/quality-scale/ | refused |
| www.bestpractices.dev | refused |
| genai.owasp.org | refused |
| www.iso.org | refused |
| github.com/tvofi/heatpump_optimizer | reached (200) |
| raw.githubusercontent.com .../README.md | reached (200) |
| img.shields.io | refused |
| developer.tibber.com | refused |
| my.home-assistant.io | refused |
| www.python.org | refused |
| hacs.xyz | refused |
| buymeacoffee.com | refused |

Refused means no HTTP response (000); the proxy log reports 403 on those hosts.
