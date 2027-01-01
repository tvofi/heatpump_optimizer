# verify-D5-6: 42 findings of D5-s6

V1: `comment_truth.py` and `mechanical.py` re-run as their headers say: every count equals the finder's, `--fix` takes each to 0, and the 8 null controls give 0 contradicted. thread_factor 1.000; load1 1.76 and 3.89, counts only, so contention does not matter. `mechanical.py` ran with --repo on a scratch git copy of the tree, which is no repository itself.

Attack on the perturbation, common to 01-38: `--fix` strikes the finder's own regex from its own copy of the text, so it must reach 0 whatever the code does. It proves nothing of the code side. That side rests on V2, whose probes have a null arm wherever one exists.

V2: `v2_a.py`, `v2_b.py`, `bare_units.py`, outputs beside them in `*.out`.

## D5-s6-01: verify, low

- V1: 2 (finder 2); perturbed 0
- V2: 2. read but undocumented keys ['rca']; id only in the brief: unlanded=0, null (id nowhere) unlanded=1
- Attacks: Refute-first: looked for a reading under which the sentence is true. The landed() docstring itself says "brief or carries", so only the self-test comment is incomplete; the omission of rca is real. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-02: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. kinds not refused as unknown: [1, 2, 3, 5, 6]; kinds used by the installs table: ['k1', 'k2', 'k3', 'k4', 'k5', 'k6']
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-03: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. first fixture after the comment (line 1157) plants 3 rows: ["f'{side[:9]} a red'", "'#12 no sha'", "'deadbeef0 gone'"]
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-04: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. real repo, orphan anchor: load_target accepted; null (malformed) refused: y_target_budgets.json: anchor is 'zz', not a full commit sha; scheduled_target (both callers' next call) refused
- Attacks: Refute-first: looked for a reading under which the sentence is true. Both callers call scheduled_target next, which does refuse the orphan anchor, so no wrong target is ever used. The docstring still places the refusal in the wrong function. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-05: verify, low

- V1: 3 (finder 3); perturbed 0
- V2: 3. parsed batches 3; ref patterns written here ['f"refs/remotes/{ctx.remote}/review/"', '"refs/tags/archive/review/"'], review_strength constants holding one ['__doc__']; rule on last line of file/docstring False (the rule is in the docstring, above Usage: True)
- Attacks: Refute-first: looked for a reading under which the sentence is true. Tried to rescue each unit. Two train pids but three batches by the reader's own rows. PREFIX_RE/VERDICT_RE are imported, the ref patterns are not. The rule stands in the module docstring, but on the last line of neither the docstring nor the file. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-06: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. heredoc of 23 lines; words on deletion/status/restore/prune: []
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-07: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. files naming it: ['tools/audit/product_reads.py']
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-08: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. --window in subcommand helps: [False, False, False], help lengths [227, 181, 317]
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-09: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. unnamed one-group batch with a pr: 1 batch; null without pr: 0
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-10: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. one ok line for a.py, one table row for b.py -> {'tests/b.py': 7, 'tests/a.py': 3}; null table alone {'tests/b.py': 7}, same script in both (ok wins) {'tests/a.py': 3}
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-11: verify, low

- V1: 4 (finder 4); perturbed 0
- V2: 4. young ci-probe 'keep-young-tip' (null old: 'delete-ci-probe'); '+' tip on handoff-body: ['archive-delete'] (null handoff/: refused); moved before tag push True, tag planted earlier False
- Attacks: Refute-first: looked for a reading under which the sentence is true. The keep for a young tip errs on the safe side. For the topic plan, the code comment above the check says that only code refs are content-checked, so the code is deliberate and the docstring is wrong. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-12: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. expected-green plants outside F1-F4: 5 ['LRc_location_read_control', 'MRc_meta_not_a_pragma_control', 'TMc_timer_does_nothing_control', 'V9_create_attribute_action_in_undriven_keydown', 'Y1_runtime_name_on_unresolved_selector_residual']
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-13: verify, low

- V1: 3 (finder 3); perturbed 0
- V2: 3. row gate retired True; code lines using FETCH_HEAD in body_push / handoff_push: [True, True]
- Attacks: Refute-first: looked for a reading under which the sentence is true. Two of the three units describe the fault the harness was built to hunt, and it may be pointed at an old script, so they are stale rather than invented. Written in the present tense of today's scripts, they are false. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-14: verify, low

- V1: 2 (finder 2); perturbed 0
- V2: 2. row writer tokens in handoff_push code: []; row '- [#1](https://github.com/tvofi/heatpump_optimizer/pull/1) —'; null plain title kept True
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-15: refute, none

- V1: 1 (finder 1); perturbed 0
- V2: 0. metric: a command returned although no branch was read; branch known -> ' `tools/audit/seat/update_pr.sh fix/x - <body-file>` (PR branch fix/x)'; null branch None -> '' (so 'no branch read, no command' can be read as: when no branch was read, none is given)
- Attacks: Refute-first: looked for a reading under which the sentence is true. REFUTED. The sentence "No branch read, no command: a guessed branch would send a fixer to push the wrong one" says what happens when no branch was read. Executed with branch None the function returns the empty string, which is that sentence. With a branch it returns "the push that names it", which is the docstring's first sentence. The finder read the conditional as an unconditional promise of no command. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, and no developer is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: none: no fault; the claim would have been I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-16: verify, low

- V1: 2 (finder 2); perturbed 0
- V2: 2. seams test plants PRs [16, 17, 18, 19, 20, 21, 22, 23, 119, 219] (docstring 'PRs 16-18: t'); (book, real) of the first tallies as run: [(1, 1), (0, 1), (2, 1), (1, 2), (0, 1), (0, 1)]
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-17: verify, low

- V1: 2 (finder 2); perturbed 0
- V2: 2. missing from docstring list: ['set-field', 'move-finding']; with brief, files [] -> receivable False; null with an issue -> True
- Attacks: Refute-first: looked for a reading under which the sentence is true. roster_lib.carry_receivable states the true rule ("a brief does not count"). No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-18: verify, low

- V1: 3 (finder 3); perturbed 0
- V2: 3. carry not landed: readback line has FAILED=False, hit=False; unwired -> ['ISSUE-UNLISTED #9']; batch with real editor, unparsable line: [('1 bogus-op G done', 'refused')], report ["roster: bogus-op G refused rc=2 v2_b.py: error: argument op: invalid choice: 'bogus-op' (choose from 'set-stag"], fell back False
- Attacks: Refute-first: looked for a reading under which the sentence is true. Consequence beyond the comment: for `append-carry G @file` a carry that did not land is reported with no FAILED word, and the op counts as done. The repair belongs in the code rather than in the docstring. The inline-text path does print FAILED. The fallback that the third unit's fixture shows comes from a stub editor without batch_edit, not from the unparsable line. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-19: verify, low

- V1: 2 (finder 2); perturbed 0
- V2: 2. rca-done derivable True; null deferred derivable False; group_hours size ZZ -> PlanError, null size L -> (35.098, 'L/production: 18.6 h + 2.92 extra rounds'); size_hours[...] in replan []
- Attacks: Refute-first: looked for a reading under which the sentence is true. The size guard in roster_sync says PlanError elsewhere in the same file, so the file contradicts itself. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-20: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. processes of the coverage read: [['git', 'ls-tree', '--name-only'], ['git', 'show', 'origin/main:dev/audit/config/rotation.json']]; null no round: ["coverage unread (a round's read: --round names the round)"], extra calls 0
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-21: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. no id: sessions=2; null with an id: 1
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-22: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. real repo, unchanged pass: ls-remote ['refs/heads/main', 'refs/heads/roster'] rc 0; null with --roster-file: 1; prints ' f7b196342017 unchanged; nothing written'
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-23: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. the write evaluated: '3 2026-01-01T00:00:00Z 1798775212\n'
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-24: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. flag reaches the started train: [('--priority', False), ('--front', False), ('--only', False), ('--skip-bad', True)] (last is the null)
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-25: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. files of that name 0; citing it ['tools/audit/seat/wt_sync.sh']; files naming wt-sync ['tools/audit/seat/wt_sync.sh']
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-26: verify, low

- V1: 3 (finder 3); perturbed 0
- V2: 3. a process standing in an old orphan seat: seat removed=True; null fresh seat kept=True; class A frees on closed=True; out 'keep  <tmp>/repo  main\nkeep  <tmp>/seats/fresh  fresh\nremove  <tmp>/seats/held (orphaned seat)\nremoved  <tmp>/seats/held\nworktree_gc: summary -- eligible 1, removed 1, kept 2'
- Attacks: Refute-first: looked for a reading under which the sentence is true. Ran the real script over throwaway directories: it removed an orphan seat in which a live process was standing. The arm is bounded (unregistered, untouched for 2 h, merged or without a readable HEAD), and it checks only for registered worktrees beneath. The repair belongs in the code (ask cwd_free there), not in the comment. Two of the three units state this one fact. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-27: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. SARIF without Accept -> 404; null with Accept -> 200
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-28: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. [('ghapi.py', ['import urllib.error', 'import urllib.parse', 'import urllib.request'], True), ('ha_typing_bump.py', ['import urllib.error', 'import urllib.request'], True)]
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-29: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. sdist-only: {'has_wheel': False, 'has_py314': True}; wheel-only: {'has_wheel': True, 'has_py314': True}; keys ['any_yanked', 'available', 'has_py314', 'has_wheel', 'http_status', 'newest_upload_iso', 'requires_dist', 'sha256']
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-30: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. lanes sharing one TreeIndex in all_paths: 6; scanned modules before/after each: [('mutation-nightly', 0), ('mutation-nightly', 165), ('mutation-ledger', 165), ('mutation-ledger', 165), ('slow', 165), ('slow', 207), ('setup-outcomes', 207), ('setup-outcomes', 209), ('nightly-ha (stable)', 209), ('nightly-ha (stable)', 210), ('nightly-ha (floor)', 210), ('nightly-ha (floor)', 210)]
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-31: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. later unreadable title waited on True; null same id False; earlier True
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-32: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. enforcement 'active', rules ['pull_request']; the module docstring says 'enforcement and the pull_request rule stay on'
- Attacks: Refute-first: looked for a reading under which the sentence is true. The module docstring states the true behaviour, so the file contradicts itself. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-33: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. documented kinds ['files', 'probes', 'dirs', 'index', 'objects', 'run_sha']; recorded but undocumented ['git']; table steps carrying a non-empty git list: 24
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-34: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. second element ['sweep1', 'sweep2'] (docstring: the second's posts); callers ['(posts, sleeps, out), then = own_completion(w, 2, finish(2, "failure"))', '(posts, sleeps, out), then = own_completion(w, 1, finish(1, "failure"))', '(posts, sleeps, out), then = own_completion(w, 1, lambda w: (setattr(w, "live_head", "H2"), finish(1, "failure")(w)))', '(posts, sleeps, out), then = own_completion(w, 1, finish(1, "success"))']
- Attacks: Refute-first: looked for a reading under which the sentence is true. The callers receive both sweeps' posts. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-35: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. CORPUS localtuya [('localtuya_owner_pump', True), ('localtuya_t1_tout', True), ('localtuya_wrong_unit', True), ('localtuya_energy', True)]; recorded corpus ['localtuya_owner_pump', 'localtuya_t1_tout', 'localtuya_wrong_unit', 'localtuya_energy']
- Attacks: Refute-first: looked for a reading under which the sentence is true. None found: the executed probe contradicts the sentence and the null arm behaves as the code says. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-36: refute, none

- V1: 1 (finder 1); perturbed 0
- V2: 0. d6_register.self_test ran 1 time(s) [('tools/merge/d6_register.py', 0)] inside ledger_merge.self_test (rc 0); its line ["  ok   the D6 register arm's own cases pass (tools/merge/d6_register.py)"]; planted failing arm: rc 1, ["  FAIL the D6 register arm's own cases pass (tools/merge/d6_register.py)"]
- Attacks: Refute-first: looked for a reading under which the sentence is true. REFUTED. ledger_merge.self_test loads the module by path (_load_arm) and runs its self_test once; a planted failing arm turns the self-test red. The finder patched sys.modules' d6_register, a different module object from the one _load_arm executes, so its zero is an artefact of the patch. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, and no developer is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: none: no fault; the claim would have been I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-37: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. labels ['MySQL/MariaDB database', 'SQLite database']; code formatting a scheme://host: ['parts = urlsplit(f"{scheme}://{rest[creds.end():]}")']
- Attacks: Refute-first: looked for a reading under which the sentence is true. The code discloses less than the docstring says, so nothing leaks. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-38: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. {'third_party_errors': 0, 'out': '<span class="badge">alt</span>', 'null_missing_local_errors': 1, 'raw_html_flagged': True}
- Attacks: Refute-first: looked for a reading under which the sentence is true. Raw HTML with a third-party source does push an error, so half of the sentence is true. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: run, it re-tests a fixed list of 54 units and finds no new one; the ledger is the real enumeration

## D5-s6-39: weaken, low

- V1: 106 (finder 106); perturbed 0
- V2: 82. of the 106 listed units 24 cite a token that the same file binds to a group id, issue or decision elsewhere, so a reader of that code can resolve it; 82 cannot; leave-one-out: without roster_edit.py (22 units) 106 becomes 84
- Attacks: Refute-first: looked for a reading under which the sentence is true. WEAKENED to 82. Criterion C5 lets a term be defined "in the code it sits on"; the finder's rule looks only inside the unit. All 39 distinct P numbers of these units also occur in dev/programme/triage or the rosters, which no unit names, so a search of the tree finds them. Most of the references are provenance beside a self-contained sentence, so a reader loses the source, not the meaning. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: units of the seat citing a bare carry or P number whose token the same file nowhere binds to a group, issue or decision
- Class: N-comment-style (C5). Seam rule: yes for the regex over every unit of the seat, but it over-includes the 24 resolvable units

## D5-s6-40: verify, low

- V1: 3 (finder 3); perturbed 0
- V2: 3. every word of the comment in the next four code lines: [(1612, True), (192, True), (205, True)]
- Attacks: Refute-first: looked for a reading under which the sentence is true. The comment words all stand in the check beneath. Only three hand-picked units are tested. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: N-comment-style is nearest (its mechanism is readability; this is C3 restatement). Seam rule: no: the three units are a fixed list in the harness

## D5-s6-41: verify, low

- V1: 1 (finder 1); perturbed 0
- V2: 1. backticked tools/ paths in strings ['tools/audit/seat/record_row.py', 'tools/audit/seat/row']; missing ['tools/audit/seat/row']
- Attacks: Refute-first: looked for a reading under which the sentence is true. The path is printed in a pull-request body, where a reader meets it. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: no: it reads record_row.py only

## D5-s6-42: verify, low

- V1: 2 (finder 2); perturbed 0
- V2: 2. [('session_yield.py', [('tracked', 146, "['git', '-C', str(repo), 'ls-files', '-z', '--', '"), ('self_test', 692, "['git', 'add', '-A']"), ('self_test', 962, "[sys.executable, '-I', str(HERE / 'session_yield.p"), ('self_test', 967, "[sys.executable, '-I', str(HERE / 'session_yield.p"), ('self_test', 971, "[sys.executable, '-I', str(HERE / 'session_yield.p")]), ('gh_read.py', [('_run_captured', 144, 'argv')])]
- Attacks: Refute-first: looked for a reading under which the sentence is true. In gh_read.py the only call is the self-test's `git --version`; in session_yield.py production code runs `git ls-files`. Neither pushes, so the two dispositions stand and only the reasons are false. No contention (counts), no gate mode, no aggregate beyond the count. What does the house do wrong: nothing, a developer tool; a developer reading it is misled. No other finding of this unit covers the same sentence.
- Metric: comment or string assertions of the named units that an executed probe of the code contradicts
- Class: I5 (docs or comments drift stale against the code), not the finder's N-comment-style, whose mechanism is sentence length. Seam rule: yes, for the reasons worded "the module runs no git/subprocess"

# Ledger sample: D5-s6

30 rows of verdict `true` drawn with seed 13 by `sample.py`, read beside their code with `sample_show.py`. **False: 1 of 30. Unsupported: 0 of 30** (miss rate 3.3 %).

The false row is 25, `carry_audit.py#eeb1bfb8e1` (line 1966). It says the fixture items "are" P308's four, P293's class A and C, P329's #3005 and #3013, CARRY 5's four of #2683 and the "None." of #2955. With the sizes the triage files give (`s6-batch74.md`, `s6-batch64.md`: class A 4, class C 1) that is 4+4+1+2+4+1 = 16 items; the fixture file holds 17. The one left out is `a7dc6fe0` (#2997). Row 21 was checked by running `measure_prefill_corpus.py`.

The `true` rows drawn rest on an `anchor:` regex that matches a line of code near the comment. That shows the named thing exists, not that the sentence is true.

```
true 1 tools/audit/seat/pr_args.sh#a26a503b76 line 2244
true 2 tools/audit/seat/prune_refs.py#b558ea4690 line 827
true 3 tools/audit/seat/verdict_audit.py#5cd4e78fee line 131
true 4 tools/audit/seat/verdict_audit.py#87313a4d35 line 33
true 5 tools/ci/selftest_scope.py#774464565c line 2246
true 6 tools/merge/ledger_merge.py#d5035d9721 line 192
true 7 tools/replay/install_replay.py#f7d73bb926 line 285
true 8 tools/audit/seat/plan_phases.py#629bdc1779 line 382
true 9 tools/audit/seat/token_ledger.py#220db3ac46 line 90
true 10 tools/audit/seat/pr_args.sh#a504ae3c3d line 722
true 11 tools/audit/seat/topic_grammar.py#e497005e93 line 232
true 12 tools/audit/seat/plan_audit.py#13f8d9af6f line 86
true 13 tools/replay/dbg_bundle_gen.py#a20ca935dd line 130
true 14 tools/audit/seat/pr_args.sh#b016482b99 line 388
true 15 tools/audit/seat/tick_loop.sh#993961f7f5 line 503
true 16 tools/ci/ghapi.py#884ccacabe line 118
true 17 tools/audit/seat/plan_phases.py#ddb6ad5e73 line 615
true 18 tools/audit/prepare_baseline.sh#36e71f0d1f line 88
true 19 tools/audit/fold_ledger.py#c2b04cc2cc line 903
true 20 tools/audit/seat/roster_sync.py#a415fb1c92 line 261
true 21 tools/devices/measure_prefill_corpus.py#be2bc5f170 line 44
true 22 tools/audit/seat/pr_args.sh#4b91cbf47d line 67
true 23 tools/ci/ha_typing_bump.py#f05de51bab line 669
true 24 tools/audit/seat/prune_refs.py#38aa6ca230 line 522
FALSE 25 tools/audit/carry_audit.py#eeb1bfb8e1 line 1966
true 26 tools/audit/seat/review_strength.py#9c1066c4a6 line 963
true 27 tools/audit/operation_runner.py#90cd3a8012 line 1165
true 28 tools/devices/gen_device_fixtures.py#72b8fcc4ad line 479
true 29 tools/audit/seat/verdict_audit.py#1e6e1064a2 line 44
true 30 tools/audit/seat/state_docs.py#f4b7e9b2d7 line 165
```

# Leads (not findings)

- `carry_audit.py#eeb1bfb8e1`, line 1966 (sampled row 25): the list of fixture items leaves out `a7dc6fe0` (#2997), 16 named of 17.
- `worktree_gc.sh`, orphan-seat arm: removes a seat a live process stands in (measured under D5-s6-26).
- `roster_queue.py`, `append-carry @file`: a carry that did not land is reported without FAILED and counts as done (D5-s6-18).
