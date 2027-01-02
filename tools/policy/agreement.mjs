// agreement.mjs -- two readers of one governance concept must give one answer
// (round-9 class I4 barrier, prototype from the root-cause seat;
// handoff/r9-rca-i4).
//
// THE SHAPE IT REFUSES. A governance concept -- which globs a rule's `paths:`
// declares, which ids a finding's class_guess may carry, which pull request a
// first-parent subject names -- gets a second reader written beside the first,
// usually across a file or a language boundary, and nothing compares them. The
// two agree on the cases their authors tried and part on the rest. `#615` wrote
// both frontmatter parsers in one diff; `#1538` moved dead_top_level_symbols off
// bare names and left dead_methods, "the same screen", on them. tests/README.md
// forbids a TEST re-implementing production (closure.py no-copies enforces it);
// nothing forbids one governance tool re-implementing another.
//
// TWO ARMS.
//  1. PAIRS. Each registered concept names its readers and a corpus -- the live
//     tree's own instances plus the boundary cases a finding has shown. Every
//     reader answers every corpus item; any disagreement is refused. A reader
//     that throws, or a corpus that is empty, is a refusal, never a pass.
//  2. DISCOVERY (the bounded direction, decision 0003). A regex source that
//     appears in two or more governance code files is a grammar written twice.
//     Each such grammar must be named in SHARED_GRAMMARS with a disposition --
//     a PAIR above that drives it, the one module that now holds it, why its
//     copies are identical on purpose, or why it is not a concept. An entry
//     whose grammar no longer spans two files
//     is DEAD -- unless it names the second reader it awaits (AN ENTRY BEFORE
//     ITS SECOND READER, below discovery). A second reader written tomorrow with a copied grammar is found
//     without anyone listing it; one with a DIFFERENT grammar is not, which is
//     why the pairs arm exists and why a fix that finds a sibling registers it.
//
//   node tools/policy/agreement.mjs [--only pairs|discovery]
// exit 0: no disagreement, no unregistered or dead grammar, no refusal.

import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { execFileSync } from 'node:child_process'
import { at, canon, canonList, gitRead, lsFiles } from './counts.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..', '..')
const rd = (rel) => fs.readFileSync(at(rel), 'utf8')
const git = (args) => gitRead(args)

// A definition that lives in a script with no exports is read from its source
// text, as policy_lint.mjs reads web-fix-wave.js's VERDICT_RE: the reader
// compared is the one that runs, never a copy made here.
function constFromSource(rel, name) {
  const m = new RegExp(`\\nconst ${name} = (/(?:\\\\.|[^/\\n])+/[a-z]*)\\n`).exec(rd(rel))
  if (!m) throw new Error(`${rel}: no top-level const ${name} regex`)
  return new Function(`return ${m[1]}`)()
}
const load = (rel) => import(pathToFileURL(at(rel)).href)
// The same for a generated object literal that is one line of JSON.
function jsonConstFromSource(rel, name) {
  const src = rd(rel)
  const i = src.indexOf(`\nconst ${name} = {`)
  if (i < 0) throw new Error(`${rel}: no top-level const ${name} object`)
  const start = src.indexOf('{', i)
  return JSON.parse(src.slice(start, src.indexOf('\n', start)))
}


// A JSON schema with every {"$ref": "#/definitions/x"} replaced by x, and
// definitions and $schema dropped: the form fold_ledger.py sync writes.
function inlineRefs(o, defs = o.definitions ?? {}) {
  if (Array.isArray(o)) return o.map((x) => inlineRefs(x, defs))
  if (!o || typeof o !== 'object') return o
  if (Object.keys(o).length === 1 && typeof o.$ref === 'string') {
    const d = defs[o.$ref.split('/').pop()]
    if (!d) throw new Error(`a $ref this reader cannot follow: ${o.$ref}`)
    return inlineRefs(d, defs)
  }
  return Object.fromEntries(Object.entries(o).filter(([k]) => k !== '$schema' && k !== 'definitions').map(([k, v]) => [k, inlineRefs(v, defs)]))
}

const CC = 'custom_components/heatpump_optimizer'
function entityLeaves(rel) {
  const out = {}
  const walk = (o, pre) => { for (const [k, v] of Object.entries(o)) (v && typeof v === 'object') ? walk(v, `${pre}${k}.`) : (out[`${pre}${k}`] = v) }
  walk(JSON.parse(rd(`${CC}/${rel}`)).entity ?? {}, '')
  if (!Object.keys(out).length) throw new Error(`${rel}: no entity section`)
  return out
}

// The Python-side readers run in agreement_py.py (its own step, under `python3 -I`
// after the job's restore from the base); this reads the JSON it wrote.
let PY = null
function py(key) {
  if (!PY) {
    const i = process.argv.indexOf('--py-json')
    if (i < 0 || !process.argv[i + 1]) throw new Error('no --py-json FILE: run `python3 -I tools/policy/agreement_py.py --run`')
    PY = JSON.parse(fs.readFileSync(process.argv[i + 1], 'utf8'))
  }
  if (!PY[key]) throw new Error(`the Python readers' JSON has no ${key}`)
  return PY[key]
}

// ---- the merge subject: one grammar, and only GitHub writes it ---------------

// The merge-commit shape, as every reader of merge-subject-pr reads it: stamp.py
// MERGE_SUBJECT_RE, delivery_status.py MERGE_SUBJECT, policy_lint.mjs
// MERGE_COMMIT_SUBJECT_RE (discovery holds the four copies to `pair:` below).
// Anchored and bounded after the number, never on ` from `: #2379 and #2401
// were merged by hand with `--subject "Merge pull request #N (<group>)"`
// (5756f2b1, 07a09406), which a ` from ` copy here and in policy_lint.mjs read
// as no merge at all while both Python readers read it.
const MERGE_SHAPE = /^Merge pull request #(\d+)\b/

// THE GUARD. A merge commit's subject is GitHub's to write, in one of its two
// templates: the merge message (`Merge pull request #N from <branch>`) or the
// pull-request title (`<title> (#N)`). A subject passed by hand reads as one
// thing to one reader and another to the next, so every first-parent merge on
// main after SUBJECT_CUTOFF carries a template subject, and no tracked merge
// writer passes one. Commits at or before the cutoff are history main cannot
// rewrite; the readers above read them, and the pair's corpus pins both.
const SUBJECT_CUTOFF = '07a09406a1cc97076a6f28581f87f313b322a6b6'
// The title template, as the host writes it: the trimmed, non-empty title, one
// space, `(#N)`. An end anchor on `(#N)` alone passed `(#8)`, `x(#8)` and `x (#08)`.
const TEMPLATE_SUBJECT = [/^Merge pull request #\d+ from \S+$/, /^\S(?:.*\S)? \(#[1-9]\d*\)$/]
// The pull_request event's checkout: GitHub's test merge of the head into the
// base, which is HEAD on the runner and never a commit on main. Reached only on
// the fallback below, when no origin/main ref exists.
const TEST_MERGE = /^Merge [0-9a-f]{40} into [0-9a-f]{40}$/
// WHAT A MERGE CALL IS: the words `pr merge`, read as one call by the forms
// gh's argv and the Python, JS and shell call forms give it, built from named
// parts; a part used at several sites is pinned by a probe at each:
//  - a word is bare or quoted (`pr`, "pr", 'pr', `pr` in backticks), starts and
//    ends at a non-word character, so `merged`, `xpr` and `$pr` are not words;
//  - a gap between words is any run of whitespace, `\`-newline continuations,
//    argv commas, comments (`#` or `//` to the line end, `/* */`) and the join of
//    two adjacent string literals (`gh pr \` + newline + `merge`,
//    `["gh", "pr" , "merge"]`, `"pr",  # c` + newline + `"merge"`, `"gh pr " "merge`);
//  - gh's options may stand in any gap, with or without a value, and a value
//    is one expression with no gap in it: a run of quoted runs (holding
//    whitespace), command substitutions, interpolation slots, bracketed
//    subscripts or call arguments and bare characters (`gh pr -t "x y" merge`,
//    `-R $(cat r)`, `-R {repo}`, `cfg["repo"]`, `join(o, r)`, `f"{o}/{r}"`, `"$O"/"$R"`);
//  - the program is NOT read: whatever expression stands before `pr` -- `gh`
//    on a path, `$GH`, `${cfg.gh}`, an f-string's `{GH}`, `%s`, `{}`, a list
//    element, a concatenated variable, a wrapper or alias named anything --
//    is the program, and none at all is a call too (a fake gh's `"pr merge"`).
//    So no spelling of the program can fall outside the reader; the price,
//    chosen here, is that prose naming the two words is read as a call, which
//    can only refuse, never pass. LEAD is the token in program position, read
//    only to anchor the call's first line, never to decide whether it is one.
// Plus the REST, MCP and GraphQL merges. What no lexical scan can read -- the
// two words in different expressions (`["gh", "pr"] + ["merge"]`), a word
// quoted or escaped inside itself (`p"r"`), a gh alias for `pr merge` -- is
// dispositioned in #2697's body; merges go through merge_pr.sh and
// merge_train.py, which pass no subject.
const QUOTE = '["\'`]'
const GAP = String.raw`(?:\s|\\\n|,|(?:#|\/\/)[^\n]*\n|\/\*[\s\S]*?\*\/|["'${'`'}][^\S\n]*["'${'`'}])+`
const word = (w) => `${QUOTE}?(?<![\\w$./-])${w}${QUOTE}?(?![\\w-])`
const SLOT = String.raw`\$?\{[^{}\n]*\}|\$\([^()\n]*\)`
// No two parts of a value can open at the same character, and a bare part is
// one character, so a run of them is read in one way and fails in linear time.
const VALUE = String.raw`(?:"[^"\n]*"|'[^'\n]*'|${'`'}[^${'`'}\n]*${'`'}|${SLOT}|\[[^[\]\n]*\]|\([^()\n]*\)|\$(?![{(])|[^\s,'"${'`'}()[\]{}$])+`
const option = (gap) => String.raw`${QUOTE}?--?[A-Za-z][\w-]*(?:=${VALUE}?)?${QUOTE}?(?:${gap}${VALUE})?`
const OPTIONS = `(?:${GAP}${option(GAP)})*`
// The lead's gaps cross a line only by a `\` continuation, so a lead is never
// the last word of the line before.
const LINE_GAP = String.raw`(?:[^\S\n]|\\\n|,)+`
const LEAD = String.raw`([^\s,([{]+(?:${LINE_GAP}${option(LINE_GAP)})*${LINE_GAP})?`
const MERGE_CALL = new RegExp(`${LEAD}${word('pr')}${OPTIONS}${GAP}${word('merge')}` +
  String.raw`|merge_pull_request|mergePullRequest|\/pulls\/\S+\/merge\b`)
// What a merge call may not carry: `gh pr merge`'s subject and body flags, long
// (`--subject x`, `--subject=x`) or short, alone or in a cluster after the
// boolean method flags, value attached or not (`-t x`, `-tx`, `-mt x`, `-dmb x`,
// `-mF f`; gh 2.98 parses each); and the REST, MCP and GraphQL merges'
// commit_title/commit_message and commitHeadline/commitBody.
const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\s"'[,])(?:--(?:subject|title|body|body-file)(?=[\s="',\]]|$)|-[mrsd]*[tbF])` +
  String.raw`|\bcommit_(?:title|message)\b|\bcommit(?:Headline|Body)\b`)
function nonTemplateMerges(log) {
  return log.split('\n').filter(Boolean).map((l) => l.split('\t')).filter(([, parents, subject], i) =>
    parents.split(' ').length >= 2 && !(i === 0 && TEST_MERGE.test(subject)) && !TEMPLATE_SUBJECT.some((r) => r.test(subject)))
}
// One step of the quote reader at text[i]: how many characters there are quoted
// text (the quote marks included, a Python triple quote read as one mark), or 0,
// so a bracket there opens nothing. By the file's language (`kind`): in a JS
// file a backtick opens a template literal and a `/` where an expression starts
// a regex literal (its `[]` class holding a `/`); in a shell or prose file a
// backtick opens a command substitution or a code span, and a `\` outside a
// quote makes the next character text. An interpolation slot -- a template's
// `${`, a Python f-string's `{` (not `{{`), a shell double quote's `$(` (not
// `${`, whose body is a word) -- is code again until the bracket that closes
// it, then the string resumes:
// a quote, a bracket or a string in the slot is the slot's, as the language
// reads it (Python 3.12 reads an f-string's own quote mark in a slot as a
// nested string). A quote holds its line ends where the language's does: a
// triple quote, a template literal, and a slot of either.
const fresh = () => ({ q: '', esc: false, f: false, span: false, slots: [] })
const SLOT_OPEN = { '{': '}', '(': ')' }
function quoted(st, text, i, kind) {
  const c = text[i]
  if (st.q) {
    if (st.esc) { st.esc = false; return 1 }
    if (c === '\\') { st.esc = true; return 1 }
    if (text.startsWith(st.q, i)) { const k = st.q.length; st.q = ''; st.f = false; return k }
    if (st.f && text.startsWith('{{', i)) return 2
    const k = st.q === '`' && kind === 'js' ? text.startsWith('${', i) && 2
      : st.f ? c === '{' && 1 : st.q === '"' && kind === 'sh' && text.startsWith('$(', i) && 2
    if (k) { st.slots.push({ q: st.q, f: st.f, span: st.span, open: text[i + k - 1], depth: 0 }); st.q = ''; st.f = false; return k }
    return 1
  }
  const top = st.slots[st.slots.length - 1]
  if (top && c === top.open) top.depth++
  else if (top && c === SLOT_OPEN[top.open] && !top.depth--) { st.slots.pop(); Object.assign(st, { q: top.q, f: top.f, span: top.span }); return 1 }
  if (c === '"' || c === "'") {
    st.q = text.startsWith(c.repeat(3), i) ? c.repeat(3) : c
    st.f = kind === 'py' && /(?<![\w])[rRbBuU]?[fF][rR]?$/.test(text.slice(Math.max(0, i - 3), i))
    st.span = st.q.length === 3
    return st.q.length
  }
  if (c === '`' && kind !== 'py') { st.q = c; st.span = kind === 'js'; return 1 }
  if (c === '\\' && kind === 'sh') return 2
  if (c === '/' && kind === 'js' && !'/*'.includes(text[i + 1]) && /(?:^|[(,=:[!&|?{};+\-*%<>~^\n]|\breturn)\s*$/.test(text.slice(Math.max(0, i - 8), i))) {
    for (let j = i + 1, cls = false; j < text.length && text[j] !== '\n'; j++) {
      if (text[j] === '\\') j++
      else if (text[j] === '[') cls = true
      else if (text[j] === ']') cls = false
      else if (text[j] === '/' && !cls) return j + 1 - i
    }
  }
  return 0
}
// Whether the reader is in a quote that holds its line ends, or in a slot of one.
const spansLines = (st) => (st.q && st.span) || st.slots.some((s) => s.span)
// Where a comment that opens at text[i], outside a quote, ends by the file's
// language (`kind`), or -1 where none opens: Python's `#`, a shell or Markdown
// word's leading `#` and JS's `//` end before their line end; JS's `/* */` past
// its `*/`, across lines. A bracket or quote mark in a comment is prose, to
// either read below.
function commentEnd(kind, text, i) {
  if (kind === 'js' && text.startsWith('/*', i)) { const e = text.indexOf('*/', i + 2); return e < 0 ? text.length : e + 2 }
  if (kind === 'js' ? text.startsWith('//', i) : text[i] === '#' && (kind === 'py' || !i || /\s/.test(text[i - 1]))) {
    const e = text.indexOf('\n', i); return e < 0 ? text.length : e
  }
  return -1
}
// The innermost bracket still open at `at`, read from `from` with the reader
// the extent uses, or -1.
function openAt(text, from, at, kind) {
  const open = []; let st = fresh()
  for (let i = from; i < at; i++) {
    const c = text[i]
    if (c === '\n' && !spansLines(st)) { st = fresh(); continue }
    const n = quoted(st, text, i, kind)
    if (n) { i += n - 1; continue }
    const e = commentEnd(kind, text, i)
    if (e >= 0) { i = e - 1; continue }
    if ('([{'.includes(c)) open.push(i)
    else if (')]}'.includes(c)) open.pop()
  }
  return open.length ? open[open.length - 1] : -1
}
// A call, not a line: what a merge call carries runs from the innermost bracket
// still open at it (or its line's start) to where that bracket closes,
// or to the first line end that is outside every bracket it opened and not
// escaped by `\`: an argv list or a call split over lines (merge_train.py's own
// merge among them) and a shell continuation are one call, and a sibling in the
// same table is not. A bracket inside a quote is text, and a line end inside a
// Python triple-quoted string or a JS template literal is the string's. A blank
// line ends it, so prose with a stray parenthesis cannot run on, except in a
// Python or JS file, where the language reads a blank line inside a bracket as
// nothing. The open bracket is read from the statement's first line, the line
// after the last blank one, so an argv wrapped after its program or exploded one
// element per line is one call; a line end there resets a quote as the forward
// read does. Where that read opens no bracket in a Python or JS file, it is
// re-read from the file's start, for the same reason: an argv holding a blank
// line before `pr` is one call. Only then, so a lexer state the file's start
// carries in (a regex literal holding a quote mark) moves no call a
// statement's own bracket already holds.
// With no bracket open the forward read starts at the line's start, as main's
// line guard reads, and a closer before `pr` that matches nothing on the line
// is skipped, not read as the call's end.
function callExtent(text, at, kind) {
  const ls = text.lastIndexOf('\n', at - 1) + 1
  let ps = ls
  for (let p; ps > 0 && (p = text.lastIndexOf('\n', ps - 2) + 1, text.slice(p, ps - 1).trim()); ps = p);
  let b = openAt(text, ps, at, kind)
  if (b < 0 && kind !== 'sh' && ps > 0) b = openAt(text, 0, at, kind)
  const start = b < 0 ? ls : b
  let depth = 0; let st = fresh()
  for (let i = start + (b < 0 ? 0 : 1); i < text.length; i++) {
    const c = text[i]
    if (c === '\n') {
      if (spansLines(st)) continue
      st = fresh()
      const next = text.indexOf('\n', i + 1)
      if (kind === 'sh' && !text.slice(i + 1, next < 0 ? text.length : next).trim()) return text.slice(start, i)
      if (b < 0 && !depth && text[i - 1] !== '\\') return text.slice(start, i)
      continue
    }
    const n = quoted(st, text, i, kind)
    if (n) { i += n - 1; continue }
    const e = commentEnd(kind, text, i)
    if (e >= 0) { i = e - 1; continue }
    if ('([{'.includes(c)) depth++
    else if (')]}'.includes(c) && --depth < 0) {
      // Before `pr`, a closer no opener of the line matches is the lead's -- a
      // case arm, a list marker, a parenthetical wrapped from the line above --
      // and closes nothing of the call's; past it, it closes what the call is in.
      if (i < at) { depth = 0; continue }
      return text.slice(start, i + 1)
    }
  }
  return text.slice(start)
}
function subjectWriters(files, read) {
  const calls = []; const bad = []
  for (const f of files) {
    const text = read(f); const kind = /\.py$/.test(f) ? 'py' : /\.(mjs|js|cjs)$/.test(f) ? 'js' : 'sh'
    for (const m of text.matchAll(new RegExp(MERGE_CALL.source, 'g'))) {
      calls.push(f)
      // The extent opens at `pr`, so a bracket the lead closes or a sibling it
      // shares a table with is not the call's; the line is the lead's.
      if (SUBJECT_ARG.test(callExtent(text, m.index + (m[1] || '').length, kind))) bad.push(`${f}:${text.slice(0, m.index).split('\n').length}`)
    }
  }
  return { calls, bad }
}
// WHICH LINE IS MAIN'S. The guard judges only merges that are on main's
// first-parent line, and a branch's own history is not: a fixer updates its
// branch by `git merge origin/main` (fixer.md step 6), and that merge's subject
// is git's, never GitHub's. Main's line, from any checkout, ends at the merge
// base of HEAD with origin/main -- HEAD itself on main's push run, the base on
// a pull request's test merge, the last main commit merged in on a recarried
// branch. The branch's own merge onto main is GitHub's to write, and main's
// push run judges it. With no origin/main ref the walk falls back to HEAD,
// where a branch's own merges are refused by name rather than passed unseen.
function mainLineEnd(g = git) {
  try { g(['rev-parse', '--verify', '--quiet', 'refs/remotes/origin/main']) } catch { return 'HEAD' }
  return g(['merge-base', 'HEAD', 'refs/remotes/origin/main']).trim()
}
function mergeSubjectGuard(report, log = null, files = null, read = rd, g = git, cutoff = SUBJECT_CUTOFF) {
  try {
    log ??= g(['log', '--first-parent', '--format=%H%x09%P%x09%s', `${cutoff}..${mainLineEnd(g)}`])
  } catch (e) { report.refused.push(`merge-subject-pr guard: cannot walk main's first-parent line past ${SUBJECT_CUTOFF.slice(0, 9)} (a shallow clone?): ${String(e.message).split('\n')[0]}`); return }
  for (const [sha, , subject] of nonTemplateMerges(log)) {
    report.refused.push(`merge-subject-pr ${sha.slice(0, 9)} ${JSON.stringify(subject)}: a merge commit whose subject is not GitHub's template. Merge through merge_train.py or merge_pr.sh, which pass no --subject; history cannot be rewritten, so the readers must now read it`)
  }
  files ??= canonList(git(['ls-files', 'tools', '.claude/workflows']).split('\n')).filter((f) => /\.(py|mjs|js|cjs|sh|md)$/.test(f)
    && !/^tools\/audit\/round\d/.test(f) && !/\/fixtures\//.test(f)
    // This file: its self-test's synthetic writers carry the flags it refuses.
    && f !== canon('tools/policy/agreement.mjs'))
  const w = subjectWriters(files, read)
  for (const at_ of w.bad) report.refused.push(`merge-subject-pr writer ${at_}: a merge call that sets the commit subject or body; GitHub's template is the only writer every reader agrees with`)
  // Named by no path here: a quoted path in this evaluating program puts that
  // file on codeowners_gap.py's surface. merge_pr.sh and merge_train.py are what
  // the scan finds today (the note line counts them).
  if (!w.calls.length) report.refused.push('merge-subject-pr guard: found no merge call under tools/ or .claude/workflows/; a scan that finds no writer checks none')
  report.note.push(`merge-subject guard: ${log.split('\n').filter(Boolean).length} first-parent commit(s) past ${SUBJECT_CUTOFF.slice(0, 9)}, ${w.calls.length} merge call(s) in ${new Set(w.calls).size} file(s)`)
}

// ---- the registered concepts ------------------------------------------------

// The six legal `paths:` shapes round 9 drove (D11-s1-71), plus every live rule.
const FM_SHAPES = {
  quoted_list: '---\ndescription: d\npaths:\n  - "tests/**"\n  - "docs/**"\n---\nbody\n',
  trailing_comment: '---\ndescription: d\npaths:\n  - "tests/**"   # the suite\n  - "custom_components/**"\n---\nbody\n',
  list_under_other_key: '---\ndescription: d\npaths:\n  - "tests/**"\nsee_also:\n  - "docs/**"\n---\nbody\n',
  single_quoted: "---\ndescription: d\npaths:\n  - 'tests/**'\n---\nbody\n",
  unquoted: '---\ndescription: d\npaths:\n  - tests/**\n---\nbody\n',
  flow_style: '---\ndescription: d\npaths: ["tests/**"]\n---\nbody\n',
  tab_indent: '---\ndescription: d\npaths:\n\t- "tests/**"\n---\nbody\n',
}

const PAIRS = [
  {
    concept: 'rule-frontmatter-paths',
    what: 'the globs a .claude/rules/*.md `paths:` key declares (decides when the harness loads the rule)',
    async corpus() {
      const live = lsFiles('.claude/rules/*').filter((f) => /\.md$/.test(f)).map((f) => [f, rd(f)])
      return [...live, ...Object.entries(FM_SHAPES).map(([k, t]) => [`shape:${k}`, t])]
    },
    async readers() {
      const pl = await load('.claude/workflows/policy_lint.mjs')
      const { parse } = await load('.claude/workflows/rules_sync.mjs')
      const tmpDir = fs.mkdtempSync(path.join(ROOT, '.agreement-fm-'))
      return {
        'policy_lint.mjs rulePaths': (text, name) => {
          const rel = path.relative(ROOT, path.join(tmpDir, name.replace(/[/:]/g, '_')))
          fs.writeFileSync(path.join(ROOT, rel), text)
          return pl.rulePaths(rel) || []
        },
        'rules_sync.mjs parse': (text, name) => parse(text, name).paths,
        cleanup: () => fs.rmSync(tmpDir, { recursive: true, force: true }),
      }
    },
  },
  {
    concept: 'finding-class-id',
    what: 'the class ids a finding\'s class_guess may carry (the ledger, the schema, the intake)',
    async corpus() {
      const ledger = Object.keys(JSON.parse(rd('dev/audit/config/bugclasses.json'))).filter((k) => !k.startsWith('_'))
      const probes = ['new', 'P99', 'I99', 'P0', 'p1', 'P1x', 'xP1', 'X1', '']
      return [...new Set([...ledger, ...probes])].map((id) => [id, id])
    },
    async readers() {
      const ledger = new Set([...Object.keys(JSON.parse(rd('dev/audit/config/bugclasses.json'))).filter((k) => !k.startsWith('_')), 'new'])
      const schema = JSON.parse(rd('dev/audit/config/finding.schema.json'))
      const enumOf = (o) => (o && typeof o === 'object' ? (o.class_guess && o.class_guess.enum) || Object.values(o).map(enumOf).find(Boolean) : null)
      const schemaEnum = new Set(enumOf(schema) || [])
      if (!schemaEnum.size) throw new Error('finding.schema.json: no class_guess enum found')
      const intake = constFromSource('.claude/workflows/audit-find.js', 'CLASS_GUESS')
      return {
        'bugclasses.json ids + "new"': (id) => ledger.has(id),
        'finding.schema.json enum': (id) => schemaEnum.has(id),
        'audit-find.js CLASS_GUESS (intake)': (id) => intake.test(id),
      }
    },
  },
  {
    // R10-TICK (g): the finder was handed a hand-kept return schema without the
    // file's enums and types, so intake rejected 35 of 44 round-10 box
    // findings on form. fold_ledger.py sync writes the driver's copy; this
    // compares every leaf of the two, so a hand edit of either side is refused.
    concept: 'finder-report-form',
    what: "the form a finder's report must take: finding.schema.json ($refs inlined, intake's validator) against audit-find.js FINDING_REPORT (the finder's return schema)",
    async corpus() {
      const leaves = (o, pre, out) => { if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) leaves(v, `${pre}/${k}`, out) } else out.add(pre); return out }
      const paths = leaves(inlineRefs(JSON.parse(rd('dev/audit/config/finding.schema.json'))), '', new Set())
      leaves(jsonConstFromSource('.claude/workflows/audit-find.js', 'FINDING_REPORT'), '', paths)
      return [...paths].sort().map((p) => [p, p])
    },
    async readers() {
      const at_ = (o) => (p) => { let x = o; for (const k of p.split('/').slice(1)) x = x == null ? undefined : x[k]; return x === undefined ? null : x }
      return {
        'finding.schema.json, $refs inlined': at_(inlineRefs(JSON.parse(rd('dev/audit/config/finding.schema.json')))),
        'audit-find.js FINDING_REPORT': at_(jsonConstFromSource('.claude/workflows/audit-find.js', 'FINDING_REPORT')),
      }
    },
  },
  {
    concept: 'merge-subject-pr',
    what: 'the pull request a first-parent subject on main names',
    async corpus() {
      return Object.keys(py('merge')).map((s) => [s, s])
    },
    // A live item that is a merge commit and that EVERY reader answers null for
    // is refused (merge_shape_guard, RCA-BULK-3 section 5, #1041): agreement
    // cannot see a misreading all readers share, and a count of zero PRs read
    // from a non-empty window is the alarm. Stamps are direct commits, never merges.
    mustAnswer: (s) => MERGE_SHAPE.test(s),
    guard: (report) => mergeSubjectGuard(report),
    async readers() {
      const pl = await load('.claude/workflows/policy_lint.mjs')
      const m = py('merge')
      return {
        'stamp.py pr_from_subject': (s) => m[s].stamp,
        'delivery_status.py subject_number': (s) => m[s].delivery_status,
        'policy_lint.mjs resolvePrFromCommit (gap recovery)': (s) => (pl.resolvePrFromCommit(s, []) || {}).pr || null,
        'policy_lint.mjs enumerateMerges (offline subject mode)': (s) => (pl.enumerateMerges([{ sha: 'x', subject: s }], null).prs[0] || {}).pr || null,
      }
    },
  },
  {
    concept: 'dead-member-liveness',
    what: 'whether a production class is live: structure.py dead_top_level_symbols (bound_references) against dead_members (reachability over methods), D7-s3-02',
    async corpus() {
      return Object.keys(py('structure')).sort().map((i) => [i, i])
    },
    async readers() {
      const rows = py('structure')
      return {
        'structure.py bound_references (top-level)': (i) => rows[i].bound,
        'structure.py dead_members (methods)': (i) => rows[i].live_methods,
      }
    },
  },
  {
    concept: 'governance-workflow-jobs',
    what: 'which workflow jobs are governance: tests/entities.py\'s pinned file list against governance_cost.py\'s GOV derivation, D11-s1-72',
    async corpus() {
      return py('governance_jobs').jobs.map((j) => [j, j])
    },
    async readers() {
      const out = py('governance_jobs')
      const gov = new Set(out.gov); const pin = new Set(out.pin)
      return { 'governance_cost.py GOV': (j) => gov.has(j), "tests/entities.py _GOV_FILES and _GOV_CI_JOBS (+ the 'briefs' null control)": (j) => pin.has(j) }
    },
  },
  {
    concept: 'budget-raise',
    what: "whether a diff is a budget raise: budget_raise_gate.py raises_between (the budget-raise-gate check) against merge_train.py Train.raise_hold (the train's approve hold; queue_pre_flight.py calls the same method), R10-TRAIN-RAISE-HOLD (#2401: the train keyed on the `*_budgets.json` path). merge_fastpath.py file_class's path routing to SERIAL is not this concept: it routes, and raise_hold decides there",
    async corpus() {
      return Object.keys(py('budget_raise')).sort().map((k) => [k, k])
    },
    async readers() {
      const rows = py('budget_raise')
      return { 'budget_raise_gate.py raises_between': (k) => rows[k].gate, 'merge_train.py Train.raise_hold': (k) => rows[k].train }
    },
  },
  {
    concept: 'entity-names',
    what: "the display name of each entity key: strings.json (what tests/entities.py's entity-name resolver reads for the contiguity check) against translations/en.json (what the archscore family_splits enumerator reads); hassfest never compares the two files' values. R9-F7.5 carry-in, route A",
    async corpus() {
      const keys = new Set()
      for (const f of ['strings.json', 'translations/en.json']) for (const k of Object.keys(entityLeaves(f))) keys.add(k)
      return [...keys].sort().map((k) => [k, k])
    },
    async readers() {
      const a = entityLeaves('strings.json'); const b = entityLeaves('translations/en.json')
      return { 'strings.json entity section': (k) => a[k] ?? null, 'translations/en.json entity section': (k) => b[k] ?? null }
    },
  },
  {
    concept: 'attribution',
    what: "the tool attribution a text carries (R10-FLY-NO-FOOTERS, widened by R12-INSTR-REF-PRIVACY-ATTRIB / P805): ref_privacy.py ATTRIBUTION (the push guard, on commit messages and comment bodies) against policy_lint.mjs attributionClasses (the body contract, kept there because pr-contract runs only the base's programs)",
    async corpus() {
      return Object.keys(py('attribution')).map((t) => [t, t])
    },
    async readers() {
      const pl = await load('tools/policy/policy_lint.mjs')
      const rows = py('attribution')
      return { 'ref_privacy.py attribution': (t) => rows[t], 'policy_lint.mjs attributionClasses': (t) => pl.attributionClasses(t) }
    },
  },
  {
    concept: 'raise-justification',
    what: "whether a pull-request body is refused on its `## Raise justification` (Triage P-F): budget_raise_gate.py justification (the budget-raise-gate check, at merge) against policy_lint.mjs raiseJustification (the body contract), which runs the gate's own --check-body but finds the heading itself, so the heading test is the one part that can drift",
    async corpus() {
      return Object.keys(py('raise_justification')).map((b, i) => [`body ${i} ${JSON.stringify(b.slice(0, 30))}`, b])
    },
    async readers() {
      const pl = await load('tools/policy/policy_lint.mjs')
      const rows = py('raise_justification')
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'agreement-raise-'))
      let n = 0
      const lint = (b) => {
        const f = path.join(dir, `body-${n++}.md`)
        fs.writeFileSync(f, b)
        return pl.raiseJustification(f, b) !== null
      }
      return { 'budget_raise_gate.py justification': (b) => rows[b], 'policy_lint.mjs raiseJustification': lint,
        cleanup: () => fs.rmSync(dir, { recursive: true, force: true }) }
    },
  },
  {
    concept: 'stored-figure-block',
    what: 'which lines of a pull-request body are refused as a stored figure block (R11-PRE-SHARED-FILES: a body stores none): tools/pr/figure_block.py verify_text (pr-contract and prepr.sh) against policy_lint.mjs figureBlockProblems (the body contract), each line number refused',
    async corpus() {
      return Object.keys(py('figure_block')).map((b, i) => [`body ${i} ${JSON.stringify(b.slice(0, 30))}`, b])
    },
    async readers() {
      const pl = await load('tools/policy/policy_lint.mjs')
      const rows = py('figure_block')
      return { 'figure_block.py verify_text': (b) => rows[b],
        'policy_lint.mjs figureBlockProblems': (b) => pl.figureBlockProblems(b).map((m) => Number(/^line (\d+):/.exec(m)[1])) }
    },
  },
]

// ---- discovery ---------------------------------------------------------------

// Normalized regex source -> disposition. `pair:<concept>` (driven above),
// `module:<path>` (one module holds it; the other files import it),
// `identical:<why>` (a grammar of ours, copied on purpose: the reason names the
// copies), or `not-a-concept:<why>` (no grammar of ours). Seeded by the root-cause seat with the round-9
// instances only; the barrier pull request classifies every entry the
// discovery arm prints. Any of them may end ` (awaits <path>)` while its
// grammar's second reader is still to land (AN ENTRY BEFORE ITS SECOND READER).
const SHARED_GRAMMARS = {
  "`([^`\\n]+)`": "identical:a backticked doc span, read as a path citation by two readers over disjoint documents: doc_claims.py's wiring arm (WIRING_DOCS, the HEAD tree only) and brief_lint.mjs's playbook arm (dev/audit/README.md, tag-scoped and basename resolution, pinned by its playbook fixtures)",
  ":\\d+(?:-\\d+)?": "identical:the trailing :line or :start-end those same two readers strip from a cited path before resolving it",
  "(if|elif|while|until)\\b|^!|\\|\\||&&|(^|\\s)(then|do|else|\\{|\\()$|^(fi|done|esac|\\}|\\))\\b|^(else|then|do)\\b": "identical:countermeasure A's errexit safe-producer grammar, in entities.py a disclosed port of the frozen finder harness r10_errexit_capture.py (e1a684789), equal to it on six trees in R10-ERREXIT-COUNTERMEASURES",
  "  ([A-Za-z][\\w-]*):": "identical:the job-id scan of a workflow's jobs: block, a disclosed copy of entities.py _workflow_job_ids in the governance-workflow-jobs reader, null-controlled by the 'briefs' job",
  "wave-.*-groups\\.json": "identical:three directory filters over the wave rosters, one listing rule",
  "const VERDICT_CLASSES = \\[([^\\]]*)\\]": "identical:the wave script's verdict-class list extractor, read in three tools",
  "const VERDICT_RE = new RegExp\\(\\n([\\s\\S]*?)\\n\\)": "identical:the wave script's verdict-regex extractor, read in two tools",
  "'([a-z][a-z0-9-]*)'": "identical:the word extractor applied to the VERDICT_CLASSES array text",
  "const KNOWN_STAGES = \\[([^\\]]*)\\]": "identical:the wave script's stage-list extractor, read by check-wave-script.mjs (the rosters' stages) and roster_lib.py's self-test (STAGE_KIND's words)",
  "'([a-z-]+)'": "identical:the word extractor applied to the KNOWN_STAGES array text, in the same two readers",
  "\\/rules\\/branches\\/main": "not-a-concept:an API path suffix; counts.mjs strips it, field_coverage.mjs matches whole paths",
  "rulesets": "not-a-concept:the GitHub endpoint word, no grammar of ours",
  "(?:\\||-\\[#\\d+\\])": "identical:the Delivery-status row anchor, counts.mjs and policy_lint.mjs",
  "[.+^${}()|[\\]\\\\]": "not-a-concept:the standard regexp-escape idiom",
  "\\.{0,2}\\/?[\\w.@-]+(\\/[\\w.@-]+)+\\.(sh|py|mjs|js)": "identical:figure_census and figure_lint's script-path word grammar (one census, one lint)",
  "[A-Za-z_][A-Za-z0-9_]*=": "identical:figure_census and figure_lint's env-assignment word",
  "##\\s+(.*?)": "identical:the h2 heading grammar, policy_lint.mjs and the record-predicate sweep",
  "\\|[\\s|:-]+\\|": "identical:the markdown table separator row, three readers",
  "[-*]\\s+\\[#(\\d+)\\]\\((?:[^()\\s]*\\/pull\\/)(\\d+)\\)": "identical:the Delivery-status row anchor, policy_lint.mjs and the record-predicate sweep",
  "refuse\\s+since-ref\\b": "identical:the `refuse since-ref` output marker, policy_lint.mjs and its env-matrix",
  "<svg class=\"setup-svg[\\s\\S]*?<\\/svg>": "identical:the setup-page SVG extractor, card.mjs and setup_qa_render.mjs",
  "\\d+\\.\\d+\\.\\d+": "not-a-concept:the semantic-version shape",
  "\\d{4}-\\d{2}-\\d{2}": "not-a-concept:the ISO calendar-date shape (enumerate.py validates a bundle's date field, tests/replay.py refuses a date in a committed fixture's file name)",
  "[\\[{]\"(\\d+)\\xb7([^\"<]+?)(?:<br/>|\")": "identical:the README flow-diagram step grammar, doc_claims.py and entities.py",
  "\\*\\*(\\d+)\\xb7([^*]+?)\\.?\\*\\*": "identical:the README flow-diagram bold-step grammar, doc_claims.py and entities.py",
  "[^a-z0-9 ]": "identical:the README table-label normaliser, doc_claims.py and entities.py",
  "const CARD_VERSION = \"(\\d+\\.\\d+\\.\\d+)\";": "identical:the card version constant, doc_claims.py and stamp.py",
  "[^a-z0-9]+": "not-a-concept:two unrelated slug normalisers (entities.py prose, gen_device_fixtures.py ids)",
  "\\{(\\w+)\\}": "not-a-concept:the Python format-placeholder token",
  "[^:\\s]+:\\d+ [A-Z_]+": "identical:the mutation ledger line key, mutation_table.py and ledger_merge.py",
  "\"version\": \"[^\"]*\"": "not-a-concept:two audit probe scripts editing a manifest fixture",
  '\\(#(\\d+)\\)': 'pair:merge-subject-pr',
  'Merge pull request #(\\d+)\\b': 'pair:merge-subject-pr',
  // R10-CI-LAYOUT P2b (integration): three grammars the layout units shared.
  "[0-9a-f]{40}": "not-a-concept:the full commit-SHA shape, policy_lint.mjs's head check and ci_probe.py's probe-push guard",
  "DERIVED=\\$\\(.*?\\)": "identical:coverage_tree.sh's DERIVED line extractor, entities.py _cir_once_count and the disclosed copy in U5b's script_runs.py null control",
  "fast\\)\\s+(SCRIPTS=.*?) ;;": "identical:coverage_tree.sh's `fast)` SCRIPTS extractor, entities.py _cir_once_count and the disclosed copy in U5b's script_runs.py null control",
  // R10-HOTFIX-SAV-ESTIMATE: the blueprint's receipt reuses the card's wood note.
  '"savings\\.wood_note": "([^"]+)"': "identical:the card's en savings.wood_note extractor, entities.py's blueprint receipt pin and the render harness r10_sav_receipt_render.py",
  // #4575: grammars the literal-only extractors did not read.
  "// DISPATCH:BEGIN[\\s\\S]*?// DISPATCH:END": "identical:audit-find.js's DISPATCH block extractor, check-wave-script.mjs and r11_denominator_planted.py",
  "docs\\/delivery\\/[^\\/]+\\.md": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, the disclosed copy of one record class (no import between node and python)",
  "dev\\/programme\\/delivery\\/[^\\/]+\\.md": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, the disclosed copy of one record class (no import between node and python)",
  "\\.claude\\/workflows\\/carry-[^\\/]+\\.json": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, the disclosed copy of one record class (no import between node and python)",
  "dev\\/programme\\/carries\\/carry-[^\\/]+\\.json": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, the disclosed copy of one record class (no import between node and python)",
  "docs\\/plan-[^\\/]+\\.md": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, the disclosed copy of one record class (no import between node and python)",
  "dev\\/programme\\/plan-[^\\/]+\\.md": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, the disclosed copy of one record class (no import between node and python)",
  "//[^\\n]*": "identical:the line-comment strip policy_lint.mjs and review_strength.py apply to a wave-script object literal before reading its pairs",
  "\\W*(?:none|n/a)\\W*$|^\\W*n/a:": "identical:the explicit-none item, policy_lint.mjs FRICTION_NONE_RE and carry_audit.py NONE_ITEM",
  "(?<=\\.)\\s": "not-a-concept:the sentence-boundary split idiom, over README prose (doc_claims.py) and a carry's text (roster_lib.py)",
  "SUMMARY_LINE=.*": "identical:run.sh's SUMMARY_LINE extractor, entities.py and merge_train.py",
  "ended_before_summary\\(\\) \\{.*?^\\}": "identical:run.sh's ended_before_summary() extractor, entities.py and merge_train.py",
  "\\bself\\._params\\b(?! = params)": "not-a-concept:one source edit made by two archscore plants, controls.py and redteam 19",
  "(?<![.\\w])_utc_step_starts\\(": "not-a-concept:one call-site rewrite repeated across standalone archscore red-team plants",
  "\"((?:[^\"\\\\]|\\\\.)*)\"": "identical:the quoted string of a strace line, lane_reads_delivery.py and selftest_scope.py",
  "(?:[-*][ \\t]+)?Carry (\\d+): (built here|dismissed)\\b(?: \\(([^)\\n]*)\\))?": "identical:postmerge.py's carry disposition line, and the generated overlay copy the r11-carries-open RCA replays",
  // R12-TRIAGE-FRICTION: policy_lint.mjs fetchPullsBySha skips stamp commits ending in (#N).
  "v\\d+\\.\\d+\\.\\d+: stamp\\b": "identical:the release stamp subject prefix, stamp.py STAMP_SUBJECT_RE and policy_lint.mjs STAMP_SUBJECT_RE",
}

const isGovernanceCode = (f) => /\.(py|mjs|js|cjs)$/.test(f)
  && /^(\.claude|tools|tests)\//.test(f) && !/^tools\/audit\/round\d/.test(f)
  && !/\/fixtures\//.test(f) && !/^tests\/(hastub|pwlane)\//.test(f)
function governanceCode() {
  return canonList(git(['ls-files']).split('\n')).filter(isGovernanceCode)
}
// A regex literal can start only where an operand can: after one of these
// punctuators or `return`. Anything else between two slashes is division or
// text in a string, which the round-9 seed run showed matching otherwise.
const JS_RE = /(?:^|[(,=:[!&|?{};>]|\breturn)\s*\/((?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n[*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n[])*)\/[gimsuy]*/gm
// A Python pattern is read by AST: what an `re` call is handed, however it is
// spelled. Run embedded, so the base's copy of this file (governance.yml's
// restore) always carries the extractor it was written with. stdin is
// {file: source}; stdout {file: [pattern]}, null for a file that will not parse.
const PY_EXTRACT = String.raw`
import ast, gc, json, multiprocessing, os, re, sys, warnings
warnings.simplefilter("ignore")
FNS = {"compile", "match", "search", "fullmatch", "findall", "finditer", "sub", "subn", "split"}
# No name bound to the re module, no re call: such a file is not parsed.
IMPORTS_RE = re.compile(r"\bimport\b[^\n]*\bre\b|\bfrom\s+re\b")
SCOPES = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)

def patterns(tree):
    mods, fns, names, calls = set(), set(), {}, []
    def bind(scope, name, value=None):
        names.setdefault(scope, {}).setdefault(name, []).append(value)
    def walk(n, chain):
        here = chain[-1]
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                bind(here, a.asname or a.name.split(".")[0])
                if isinstance(n, ast.Import) and a.name == "re":
                    mods.add(a.asname or "re")
                if isinstance(n, ast.ImportFrom) and n.module == "re" and a.name in FNS:
                    fns.add(a.asname or a.name)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                if isinstance(t, ast.Name):
                    bind(here, t.id, n.value)
                else:
                    walk(t, chain)
            if n.value:
                walk(n.value, chain)
            return
        elif isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            bind(here, n.id)
        elif isinstance(n, ast.arg):
            bind(here, n.arg)
        elif isinstance(n, ast.Global):
            for name in n.names:
                bind(tree, name)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bind(here, n.name)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            bind(here, n.name)
        elif isinstance(n, ast.Call):
            calls.append((n, chain))
        if isinstance(n, SCOPES):
            chain = chain + [n]
        for c in ast.iter_child_nodes(n):
            walk(c, chain)
    walk(tree, [tree])

    def value(e, chain, seen=()):
        if isinstance(e, ast.Constant) and isinstance(e.value, (str, bytes)):
            return e.value
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            a, b = value(e.left, chain, seen), value(e.right, chain, seen)
            return a + b if a is not None and type(a) is type(b) else None
        if isinstance(e, ast.Name):
            for i in range(len(chain) - 1, -1, -1):
                s = chain[i]
                # a class body's names are not visible to the functions in it
                if isinstance(s, ast.ClassDef) and i != len(chain) - 1:
                    continue
                v = names.get(s, {}).get(e.id)
                if v is not None:
                    if len(v) != 1 or v[0] is None or (s, e.id) in seen:
                        return None
                    return value(v[0], chain[:i + 1], seen + ((s, e.id),))
        return None

    out = []
    for n, chain in calls:
        f = n.func
        if not (isinstance(f, ast.Attribute) and f.attr in FNS and isinstance(f.value, ast.Name) and f.value.id in mods
                or isinstance(f, ast.Name) and f.id in fns):
            continue
        a = n.args[0] if n.args else next((k.value for k in n.keywords if k.arg == "pattern"), None)
        v = value(a, chain) if a is not None else None
        if v is not None:
            out.append(v.decode("latin-1") if isinstance(v, bytes) else v)
    return out

def extract(item):
    f, src = item
    if not IMPORTS_RE.search(src):
        return f, []
    # A tree is millions of nodes the collector would rescan while it grows.
    gc.disable()
    try:
        return f, patterns(ast.parse(src.lstrip("\ufeff")))
    except (SyntaxError, ValueError, RecursionError):
        return f, None
    finally:
        gc.enable()

files = sorted(json.load(sys.stdin).items(), key=lambda i: -len(i[1]))
jobs = min(4, os.cpu_count() or 1) if sum(len(s) for _, s in files) > 1 << 20 else 1
if jobs > 1:
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        got = dict(pool.imap_unordered(extract, files))
else:
    got = dict(map(extract, files))
json.dump(got, sys.stdout)
`
function pyPatterns(sources, python) {
  return JSON.parse(execFileSync(python, ['-I', '-c', PY_EXTRACT], { input: JSON.stringify(sources), encoding: 'utf8', maxBuffer: 1 << 26 }))
}
// A JS grammar written as a string: `RegExp(...)` of a literal, a slot-free
// template, a String.raw, or a const this file binds to one. Comments are
// blanked first; a concatenation or a slot is not read.
const JS_STR = String.raw`(?:String\.raw\s*${'`'}(?:\\[\s\S]|(?!\$\{)[^\\${'`'}])*${'`'}|'(?:\\[\s\S]|[^\\'\n])*'|"(?:\\[\s\S]|[^\\"\n])*"|${'`'}(?:\\[\s\S]|(?!\$\{)[^\\${'`'}])*${'`'})`
const JS_REGEXP_CALL = new RegExp(String.raw`(?<![\w$.])RegExp\(\s*(${JS_STR}|[A-Za-z_$][\w$]*)\s*[,)]`, 'g')
const JS_ESCAPES = { n: '\n', t: '\t', r: '\r', f: '\f', v: '\v', b: '\b', 0: '\0', '\n': '' }
function jsString(lit) {
  if (lit.startsWith('String.raw')) return lit.slice(lit.indexOf('`') + 1, -1)
  return lit.slice(1, -1).replace(/\\(?:x([0-9a-fA-F]{2})|u\{([0-9a-fA-F]+)\}|u([0-9a-fA-F]{4})|([\s\S]))/g,
    (_, x, u, v, c) => (c === undefined ? String.fromCodePoint(parseInt(x ?? u ?? v, 16)) : JS_ESCAPES[c] ?? c))
}
function jsCode(text) {
  let out = ''; let from = 0; let st = fresh()
  for (let i = 0; i < text.length; i++) {
    if (text[i] === '\n' && !spansLines(st)) { st = fresh(); continue }
    const n = quoted(st, text, i, 'js')
    if (n) { i += n - 1; continue }
    const e = commentEnd('js', text, i)
    if (e < 0) continue
    out += text.slice(from, i) + text.slice(i, e).replace(/[^\n]/g, ' ')
    from = e; i = e - 1
  }
  return out + text.slice(from)
}
function regExpStrings(text) {
  if (!text.includes('RegExp(')) return []
  const code = jsCode(text)
  return [...code.matchAll(JS_REGEXP_CALL)].flatMap(([, a]) => {
    if (/^(?:String\.raw|['"`])/.test(a)) return [jsString(a)]
    const name = a.replaceAll('$', '\\$')
    const bound = [...code.matchAll(new RegExp(String.raw`(?<![\w$.])(?:const|let|var)\s+${name}(?![\w$])(?:\s*=\s*(${JS_STR})(?=[^\S\n]*(?:;|$)(?!\s*\+)))?`, 'gm'))]
    return bound.length === 1 && bound[0][1] ? [jsString(bound[0][1])] : []
  })
}
// One key for one grammar, however its language spells it: a control character
// as its escape, and no backslash before a quote or a slash, which escape the
// literal's delimiter and not the grammar.
const CONTROL = { '\n': '\\n', '\t': '\\t', '\r': '\\r', '\f': '\\f', '\v': '\\v' }
const canonSource = (r) => r.replace(/[\n\t\r\f\v]/g, (c) => CONTROL[c]).replace(/\\([\s\S])/g, (m, c) => ('"\'/`'.includes(c) ? c : m))
const norm = (r) => r.replace(/^\^/, '').replace(/\$$/, '').replaceAll('\\s*', '').replaceAll('[ \\t]*', '')

function discovery(report, files = governanceCode(), read = rd, registry = SHARED_GRAMMARS, pairNames = PAIRS.map((p) => p.concept), hist = null, python = 'python3') {
  const occ = new Map()
  const add = (f, raw) => { const r = canonSource(raw); if (r.length < 8) return; const k = norm(r); if (!occ.has(k)) occ.set(k, new Set()); occ.get(k).add(f) }
  const py = {}
  for (const f of files) {
    const s = read(f)
    if (f.endsWith('.py')) { py[f] = s; continue }
    for (const m of s.matchAll(JS_RE)) if (!/^\s/.test(m[1])) add(f, m[1])
    for (const r of regExpStrings(s)) add(f, r)
  }
  if (Object.keys(py).length) {
    let got = {}
    try { got = pyPatterns(py, python) } catch (e) { report.refused.push(`discovery: the Python extractor (${python}) did not run: ${String(e.message).split('\n')[0]}`); return }
    for (const f of Object.keys(py)) {
      if (!got[f]) { report.refused.push(`discovery ${f}: not parsed, so its grammars are unread`); continue }
      for (const r of got[f]) add(f, r)
    }
  }
  if (!files.length || !occ.size) { report.refused.push('discovery: enumerated no governance code or no grammar'); return }
  const shared = [...occ].filter(([k, fs_]) => fs_.size >= 2 && k.length >= 8)
  const pairs = new Set(pairNames)
  const keyed = new Map(Object.keys(registry).map((k) => [canonSource(k), k]))
  for (const [k, fs_] of shared) {
    const d = registry[keyed.get(k)]
    if (!d) { report.unregistered.push(`${JSON.stringify(k)} in ${[...fs_].sort().join(', ')}`); continue }
    if (!/^(pair|module|identical|not-a-concept):\S/.test(d)) report.refused.push(`discovery ${JSON.stringify(k)}: disposition ${JSON.stringify(d)} is not pair:, module:, identical: or not-a-concept:`)
    if (d.startsWith('pair:') && !pairs.has(d.slice(5))) report.refused.push(`discovery ${JSON.stringify(k)}: names pair ${d.slice(5)}, which is not registered`)
  }
  for (const [c, k] of keyed) {
    const w = AWAITS.exec(registry[k])
    if (shared.some(([s]) => s === c)) { if (w) report.note.push(`discovery ${JSON.stringify(k)}: a second file reads it, so its (awaits ${w[1]}) clause is spent: drop it`); continue }
    if (!w) { report.dead.push(`SHARED_GRAMMARS ${JSON.stringify(k)} no longer spans two files`); continue }
    awaiting(report, k, registry[k].slice(0, w.index), w[1], occ.get(c)?.size ?? 0, files, pairs, hist ??= headHistory())
  }
  report.note.push(`discovery: ${files.length} governance code files, ${occ.size} distinct grammars, ${shared.length} shared by two or more files`)
}

// AN ENTRY BEFORE ITS SECOND READER (#3100). CI grades a pull request with the
// base's copy of this file, SHARED_GRAMMARS with it (governance.yml's restore),
// so the pull request that adds a grammar's second reader is graded by a
// registry that must already hold the entry; and an entry that lands first
// spans one file, which main's own push run reads DEAD. So an ordinary
// disposition may end ` (awaits <path>)`, and the entry is not DEAD at one file
// while every one of these holds: exactly one file reads the grammar; <path> is
// governance code, is not in the tree, and was never on HEAD's history (a
// reader that left is not awaited, so a reader removed later reads DEAD as
// before); and the clause landed at most AWAIT_DAYS before HEAD, by committer
// date on HEAD's first-parent line. Each refusal is DEAD, with its reason.
// Once a second file reads the grammar the entry is an ordinary two-file entry
// the base copy accepts unchanged, so the reader's pull request needs no edit
// to this pinned file; the spent clause is then a note, never a refusal,
// because only an edit to this file could cure it and the base copy never sees
// that edit. For the same reason the age bound is fatal only where the
// registry graded is the one HEAD commits (main's push run, a local run): a
// pull request that drops an expired entry is graded by the base's copy,
// which still holds it, and reads a note, as does any run whose registry
// differs from HEAD's: HEAD's history does not date the registry it grades. dev/audit/harnesses/agreement_two_pr.mjs
// runs the sequence through real commits.
const AWAITS = / \(awaits ([^()\s]+)\)$/
const AWAIT_DAYS = 7
const SELF = path.relative(ROOT, fileURLToPath(import.meta.url))
function headHistory(g = git, self = SELF, read = () => fs.readFileSync(at(self), 'utf8')) {
  const one = (args) => { try { return g(args).trim() } catch { return '' } }
  const ct = (args) => Number(one(['log', '-1', '--format=%ct', ...args]))
  return {
    shallow: () => one(['rev-parse', '--is-shallow-repository']) !== 'false',
    existed: (p) => one(['log', '-1', '--format=%h', 'HEAD', '--', p]) || null,
    days: (needle) => { if (!one(['show', `HEAD:${self}`]).includes(needle)) return NaN; const t = ct(['--first-parent', `-S${needle}`, 'HEAD', '--', self]); return t ? (ct(['HEAD']) - t) / 86400 : NaN },
    own: () => one(['show', `HEAD:${self}`]) === read().trim(),
  }
}
function awaiting(report, k, d, p, readers, files, pairs, h) {
  const dead = (why) => report.dead.push(`SHARED_GRAMMARS ${JSON.stringify(k)} awaits ${p}, ${why}`)
  if (!/^(pair|module|identical|not-a-concept):\S/.test(d) || (d.startsWith('pair:') && !pairs.has(d.slice(5)))) return dead('but its disposition is no registered pair:, module:, identical: or not-a-concept:')
  if (readers !== 1) return dead('but no file reads its grammar')
  if (!isGovernanceCode(p)) return dead('which is not a governance code path discovery reads')
  if (files.includes(p)) return dead('which is in the tree and does not read its grammar')
  if (h.shallow()) return dead(`but HEAD's history is shallow, so whether ${p} ever existed is unknowable`)
  const was = h.existed(p)
  if (was) return dead(`which existed at ${was}: a reader that left is not awaited`)
  if (!h.own()) return report.note.push(`discovery ${JSON.stringify(k)}: awaits ${p}; graded by a registry this tree edits, so main's push run decides its age`)
  const n = h.days(`(awaits ${p})`)
  if (!(n >= 0)) return dead("but its age is unknowable: HEAD's first-parent line does not date the clause, or dates it after HEAD")
  if (n > AWAIT_DAYS) return dead(`a clause ${n.toFixed(1)} days old, past the ${AWAIT_DAYS}-day bound: land the reader or drop the entry`)
  report.note.push(`discovery ${JSON.stringify(k)}: one file reads it, awaiting ${p}`)
}

async function pairsArm(report, pairs = PAIRS) {
  for (const p of pairs) {
    let corpus; let readers
    try { corpus = await p.corpus(); readers = await p.readers() } catch (e) { report.refused.push(`${p.concept}: ${String(e.message).split('\n')[0]}`); continue }
    const names = Object.keys(readers).filter((k) => k !== 'cleanup')
    if (!corpus.length || names.length < 2) { report.refused.push(`${p.concept}: ${corpus.length} corpus item(s), ${names.length} reader(s)`); readers.cleanup?.(); continue }
    let diverge = 0
    try {
      for (const [name, item] of corpus) {
        const ans = {}
        const comparing = []
        for (const n of names) {
          const a = readers[n](item, name)
          const nar = readers[n].narrow
          if (nar && nar.test(String(item))) {
            // A declared narrow reader must stay narrow on its shape; an answer there is a stale asymmetry.
            if (a != null) { diverge++; report.divergent.push(`${p.concept} ${JSON.stringify(name)}: ${n} was declared blind to this shape (${readers[n].why}) and now answers ${JSON.stringify(a)}: drop its \`narrow\``) }
            continue
          }
          ans[n] = JSON.stringify(a)
          comparing.push(n)
        }
        if (p.mustAnswer && p.mustAnswer(item) && comparing.every((n) => ans[n] === 'null')) {
          diverge++
          report.divergent.push(`${p.concept} ${JSON.stringify(name)}: every reader answers null for a live item that must name one (merge-shape guard)`)
          continue
        }
        if (new Set(comparing.map((n) => ans[n])).size === 1) continue
        diverge++
        report.divergent.push(`${p.concept} ${JSON.stringify(name.length > 60 ? name.slice(0, 57) + '...' : name)}: ${comparing.map((n) => `${n}=${ans[n]}`).join('  ')}`)
      }
    } catch (e) { report.refused.push(`${p.concept}: a reader threw: ${String(e.message).split('\n')[0]}`) } finally { readers.cleanup?.() }
    report.note.push(`pair ${p.concept}: ${names.length} readers, ${corpus.length} items, ${diverge} divergent`)
    p.guard?.(report)
  }
}

// --self-test: the instrument refuses each shape it exists to refuse, driven on
// synthetic readers and a synthetic tree, so a comparator that stopped comparing
// reads red here (fixer.md step 2: a check is shown failing on its defect).
async function selfTest() {
  const probes = []
  const run = async (name, pair, want) => {
    const r = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }
    await pairsArm(r, [pair])
    probes.push([name, want(r)])
  }
  const mk = (readers, corpus, extra = {}) => ({ concept: 'synthetic', corpus: async () => corpus, readers: async () => readers, ...extra })
  const items = [['a', 'a'], ['b', 'b']]
  await run('agreeing readers pass', mk({ x: (i) => i, y: (i) => i }, items), (r) => !r.divergent.length && !r.refused.length)
  await run('a disagreeing reader is divergent', mk({ x: (i) => i, y: (i) => (i === 'b' ? 'z' : i) }, items), (r) => r.divergent.length === 1)
  await run('a reader that throws is refused, never a pass', mk({ x: (i) => i, y: () => { throw new Error('boom') } }, items), (r) => r.refused.length === 1)
  await run('an empty corpus is refused', mk({ x: (i) => i, y: (i) => i }, []), (r) => r.refused.length === 1)
  await run('one reader is refused', mk({ x: (i) => i }, items), (r) => r.refused.length === 1)
  const nar = Object.assign((i) => (i === 'a' ? 'A' : i), { narrow: /^a$/, why: 'synthetic' })
  await run('a stale narrow declaration is divergent', mk({ x: (i) => i, y: nar }, items), (r) => r.divergent.length === 1)
  await run('every reader null on a must-answer item is refused (merge-shape guard)', mk({ x: () => null, y: () => null }, items, { mustAnswer: (i) => i === 'a' }), (r) => r.divergent.length === 1)
  await run('null on an item that need not answer passes', mk({ x: () => null, y: () => null }, items), (r) => !r.divergent.length)
  await run("a pair's guard runs with its pair", mk({ x: (i) => i, y: (i) => i }, items, { guard: (r) => r.refused.push('guard ran') }), (r) => r.refused.length === 1)
  // The merge-subject guard, on a synthetic first-parent log and synthetic writers.
  const H = (c) => c.repeat(40)
  const mlog = (rows) => rows.map(([sha, parents, subject]) => `${sha}\t${parents}\t${subject}`).join('\n') + '\n'
  const guard = (rows, files) => {
    const r = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }
    mergeSubjectGuard(r, mlog(rows), Object.keys(files), (f) => files[f])
    return r.refused
  }
  const writers = { 'x/merge.sh': 'gh pr merge $PR --merge --match-head-commit $S\n', 'x/train.py': 'self.run(["gh", "pr", "merge", n, "--merge"])\n' }
  probes.push(['both GitHub templates pass the merge-subject guard', !guard([
    [H('a'), `${H('1')} ${H('2')}`, 'Merge pull request #7 from tvofi/x'], [H('b'), `${H('1')} ${H('2')}`, 'record: rows (#8)']], writers).length])
  probes.push(['a hand-written merge subject is refused (#2379, 5756f2b1)', guard([
    [H('a'), `${H('1')} ${H('2')}`, 'Merge pull request #2379 (R10-SENSOR-PAYLOAD)']], writers).length === 1])
  probes.push(['a title-only merge subject is refused', guard([[H('a'), `${H('1')} ${H('2')}`, 'fix: a title']], writers).length === 1])
  probes.push(['a single-parent commit is not a merge', !guard([[H('a'), H('1'), 'v7.0.1: stamp']], writers).length])
  probes.push(["the runner's test merge at HEAD is skipped, and refused anywhere else", !guard([
    [H('a'), `${H('1')} ${H('2')}`, `Merge ${H('3')} into ${H('4')}`]], writers).length && guard([
    [H('a'), `${H('1')} ${H('2')}`, 'Merge pull request #7 from tvofi/x'], [H('b'), `${H('1')} ${H('2')}`, `Merge ${H('3')} into ${H('4')}`]], writers).length === 1])
  const msp = PAIRS.find((p) => p.concept === 'merge-subject-pr')
  probes.push(["merge-subject-pr's null guard covers a hand merge's custom tail, and not a subject naming no pull request",
    msp.mustAnswer('Merge pull request #2379 (R10-SENSOR-PAYLOAD)') && !msp.mustAnswer('Merge pull request from a fork')])
  probes.push(['a merge call that passes --subject is refused', guard([], { ...writers, 'tools/x.sh': 'gh pr merge 9 --merge --subject "Merge pull request #9 (x)"\n' }).length === 1])
  // The title template is the host's `<title> (#N)`: a trimmed, non-empty
  // title, one space, a pull-request number. An end-anchored `(#N)` alone also
  // passes subjects GitHub never writes.
  const one = (subject) => guard([[H('a'), `${H('1')} ${H('2')}`, subject]], writers).length === 1
  probes.push(["a subject GitHub's title template never writes is refused", ['(#8)', 'x(#8)', ' x (#8)', 'x  (#8)', 'x (#08)', 'x (#0)', 'x \t(#8)'].every(one)])
  probes.push(['null control: titles of the host shape pass, a parenthesis in the title included',
    !['x (#8)', 'fix: a (b) (#8)', 'Revert "y (#7)" (#8)'].some(one)])
  // The writer scan reads the whole command: a `--subject` on a continuation
  // line, or inside an argv list split over lines, is the same call.
  const wr = (src) => guard([], { ...writers, 'tools/x': src })
  probes.push(['a --subject on a shell continuation line is refused, at the call line', ((r) => r.length === 1 && r[0].includes('tools/x:2:'))(
    wr('set -e\ngh pr merge 9 --merge \\\n  --subject "Merge pull request #9 (x)"\n'))])
  probes.push(['a --subject in an argv list split over lines is refused', wr('self.run(["gh", "pr", "merge", n, "--merge",\n         "--subject", s])\n').length === 1])
  probes.push(['runs of whitespace inside "gh pr merge" are still a merge call: a --subject on "gh  pr<TAB>merge" is refused', wr('gh  pr\tmerge 9 --merge --subject "Merge pull request #9 (x)"\n').length === 1])
  probes.push(['a shell continuation inside "gh pr merge" is still a merge call: its --subject is refused, at the call line', ((r) => r.length === 1 && r[0].includes('tools/x:1:'))(
    wr('gh pr \\\n  merge 9 --merge --subject "Merge pull request #9 (x)"\n'))])
  // Every spelling of one merge call that gh's argv and the Python, JS and shell
  // call forms accept, one probe each; each must be refused at the call's line.
  const S = '"Merge pull request #9 (x)"'
  const SPELLINGS = [
    ['a continuation between "gh" and "pr"', `gh \\\n  pr merge 9 --merge --subject ${S}\n`],
    ['a continuation with no space before it', `gh pr\\\nmerge 9 --merge --subject ${S}\n`],
    ['a continuation in every gap', `gh \\\n  pr \\\n  merge 9 \\\n  --subject ${S}\n`],
    ['"merge" double-quoted', `gh pr "merge" 9 --merge --subject ${S}\n`],
    ["'merge' single-quoted", `gh pr 'merge' 9 --merge --subject ${S}\n`],
    ['"pr" double-quoted', `gh "pr" merge 9 --merge --subject ${S}\n`],
    ['"gh" double-quoted', `"gh" pr merge 9 --merge --subject ${S}\n`],
    ['an option and value between "pr" and "merge"', `gh pr -R o/r merge 9 --merge --subject ${S}\n`],
    ['an option=value between "pr" and "merge"', `gh pr --repo=o/r merge 9 --merge --subject ${S}\n`],
    ['an option before "pr"', `gh --repo o/r pr merge 9 --merge --subject ${S}\n`],
    ['the program in a variable', `GH=gh\n$GH pr merge 9 --merge --subject ${S}\n`, 2],
    ['the program in a braced, quoted variable', `"\${GH}" pr merge 9 --merge --subject ${S}\n`],
    ['the program on a path', `/usr/local/bin/gh pr merge 9 --merge --subject ${S}\n`],
    ['inside a command substitution', `out=$(gh pr merge 9 --merge --subject ${S})\n`],
    ['a single-quoted argv', `run(['gh', 'pr', 'merge', n, '--subject', s])\n`],
    ['a single-quoted argv split over lines', `run(['gh', 'pr',\n     'merge', n, '--subject', s])\n`],
    ['whitespace before an argv comma', `run(["gh", "pr" , "merge", n, "--subject", s])\n`],
    ['an argv option and value between "pr" and "merge"', `run(["gh", "pr", "--repo", repo, "merge", n, "--subject", s])\n`],
    ['an argv option with a quoted value between "pr" and "merge"', `run(["gh", "pr", "--repo", "o/r", "merge", n, "--subject", s])\n`],
    ['a shell option with a quoted value between "pr" and "merge"', `gh pr -R "$REPO" merge 9 --merge --subject ${S}\n`],
    ['an argv whose program is a variable', `run([GH, "pr", "merge", n, "-t", s])\n`],
    // The quoted arm's own gap, in the shapes the first arm's gaps are pinned in.
    ['a variable-program argv with whitespace before a comma', `run([GH, "pr" , "merge", n, "-t", s])\n`],
    ['a variable-program argv split over lines', `run([GH, "pr",\n    "merge", n, "-t", s])\n`],
    ['a variable-program argv with an option between "pr" and "merge"', `run([GH, "pr", "--repo", r, "merge", n, "-t", s])\n`],
    ['a variable-program JS argv with a run of spaces', `execFileSync(GH, ['pr',  'merge', n, '--subject', s])\n`],
    ['a quoted multi-word option value between "pr" and "merge"', `gh pr --subject "x y" merge 9 --merge\n`],
    ['a quoted multi-word short-option value between "pr" and "merge"', `gh pr -t 'x y' merge 9 --merge\n`],
    ['a quoted multi-word option value before "pr"', `gh -R "o/r x" pr merge 9 --subject x\n`],
    ['an argv option with a multi-word value between "pr" and "merge"', `run(["gh", "pr", "--subject", "x y", "merge", n])\n`],
    ['a quoted multi-word option=value between "pr" and "merge"', `gh pr --subject="x y" merge 9 --merge\n`],
    ['the program in a variable with a default', `\${GH:-gh} pr merge 9 --merge --subject ${S}\n`],
    ['the program from a command substitution', `$(command -v gh) pr merge 9 --merge --subject ${S}\n`],
    ['the program as gh.exe', `gh.exe pr merge 9 --merge --subject ${S}\n`],
    ['a program whose name only ends in "gh" (a wrapper)', `hgh pr merge 9 --subject ${S}\n`],
    // An interpolated program in the one string literal.
    ['an f-string program', `os.system(f"{GH} pr merge {n} --subject x")\n`],
    ['an f-string program of another name', `os.system(f"{gh_bin} pr merge {n} --subject x")\n`],
    ['an f-string attribute program under shell=True', `subprocess.run(f"{self.gh} pr merge {n} -t x", shell=True)\n`],
    ['a %-format program', `os.system("%s pr merge %s --subject x" % (GH, n))\n`],
    ['a .format program', `os.system("{} pr merge {} -t x".format(GH, n))\n`],
    ['a JS template program that is no identifier', 'execSync(`${cfg.gh} pr merge ${n} --subject x`)\n'],
    // An option value that is a substitution or slot holding whitespace.
    ['an unquoted command substitution value between "pr" and "merge"', `gh pr -R $(cat r) merge 9 -t x\n`],
    ['a braced default value holding whitespace between "pr" and "merge"', `gh pr -R \${REPO:-o/r x} merge 9 -t x\n`],
    ['an f-string slot value holding whitespace between "pr" and "merge"', `os.system(f"gh pr -R {a or b} merge {n} -t x")\n`],
    ['a tuple argv with no spaces', `run(("gh","pr","merge",n,"--subject",s))\n`],
    ['os.spawnlp-style separate arguments', `os.spawnlp(os.P_WAIT, "gh", "gh", "pr", "merge", n, "--subject", s)\n`],
    ['asyncio.create_subprocess_exec arguments', `await asyncio.create_subprocess_exec("gh", "pr", "merge", n, "-t", s)\n`],
    ['a shell string in Python (shell=True, os.system, shlex.split)', `os.system(f"gh pr merge {n} --merge --subject '{s}'")\n`],
    ["JS execFileSync's argv", `execFileSync('gh', ['pr', 'merge', n, '--subject', s])\n`],
    ['a JS template literal', 'execSync(`gh pr merge ${n} --merge --subject "${s}"`)\n'],
    ['--subject=value', `gh pr merge 9 --merge --subject=${S}\n`],
    ['-t with its value attached', `gh pr merge 9 --merge -tSubject\n`],
    ['-t clustered after the method flag', `gh pr merge 9 -mt ${S}\n`],
    ['-b clustered after two boolean flags', `gh pr merge 9 -dmb body\n`],
    ['-F clustered after the method flag', `gh pr merge 9 -mF body.txt\n`],
    ['--body-file', `gh pr merge 9 --merge --body-file body.txt\n`],
    ["the REST merge's commit_title", `gh api -X PUT repos/o/r/pulls/9/merge -f commit_title=x\n`],
    ["the GraphQL merge's commitHeadline", `gh api graphql -f query='mutation { mergePullRequest(input: {pullRequestId: $id, commitHeadline: "x"}) { clientMutationId } }'\n`],
  ]
  for (const [what, src, line = 1] of SPELLINGS) {
    probes.push([`spelling: ${what} is still a merge call, refused at its line`, ((r) => r.length === 1 && r[0].includes(`tools/x:${line}:`))(wr(src))])
  }
  // Null controls of the same parts: what the parts must not read as a writer.
  const NOT_WRITERS = [
    ['a word that only begins with "merge" is not the merge command', `gh pr merged 9 --subject ${S}\n`],
    ['another pr subcommand, with -t of its own, is not a merge call', `gh pr view 9 --json title -t '{{.title}}'\n`],
    ['a variable program running another pr subcommand is not a merge call', `$GH pr view 9 --body x\n`],
    ['a backslash before CRLF is no continuation in bash: the next line is another command', `gh pr merge 9 --merge \\\r\n  --subject ${S}\n`],
    ['a comment line after a continuation ends the command', `gh pr merge 9 --merge \\\n  # note\n  --subject x\n`],
    ['-A takes a value, so "-Amt" is no -t', `gh pr merge 9 --merge -Amt@example.com\n`],
    ['a word that only ends in "pr" is not the pr command', `gh xpr merge 9 --subject ${S}\n`],
    ['the boolean flags alone set no subject', `gh pr merge 9 -m -d --match-head-commit h --auto\n`],
  ]
  for (const [what, src] of NOT_WRITERS) probes.push([`null control: ${what}`, !wr(src).length])
  // The program is not read, so its class is every expression in program
  // position. Each shape below interpolates each program expression; with
  // `merge` the call's subject is refused at its line, with `view` nothing is.
  const PROGRAMS = ['gh', '/usr/bin/gh', 'GH', 'gh_bin', 'self.gh', 'cfg.gh', 'os.environ["GH"]', 'shutil.which("gh")', 'hgh']
  const SHAPES = [
    ['an f-string', (p, v) => `os.system(f"{${p}} pr ${v} {n} --subject x")`],
    ['an f-string under shell=True', (p, v) => `subprocess.run(f"{${p}} pr ${v} {n} -t x", shell=True)`],
    ['a %-format', (p, v) => `os.system("%s pr ${v} %s --subject x" % (${p}, n))`],
    ['a named %-format', (p, v) => `os.system("%(gh)s pr ${v} %(n)s -t x" % {"gh": ${p}, "n": n})`],
    ['a .format', (p, v) => `os.system("{} pr ${v} {} -t x".format(${p}, n))`],
    ['a named .format', (p, v) => `os.system("{gh} pr ${v} {n} -t x".format(gh=${p}, n=n))`],
    ['a JS template literal', (p, v) => `execSync(\`\${${p}} pr ${v} \${n} --subject x\`)`],
    ['a concatenation', (p, v) => `os.system(${p} + " pr ${v} " + n + " --subject x")`],
    ['a JS concatenation', (p, v) => `execSync(${p} + ' pr ${v} ' + n + ' -t x')`],
    ['a list join', (p, v) => `os.system(" ".join([${p}, "pr", "${v}", n, "--subject", x]))`],
    ['an argv', (p, v) => `run([${p}, "pr", "${v}", n, "-t", x])`],
    ['a JS argv', (p, v) => `execFileSync(${p}, ['pr', '${v}', n, '-t', x])`],
    ['a shell command substitution', (p, v) => `$(${p}) pr ${v} 9 --subject x`],
    ['a shell backtick substitution', (p, v) => `\`${p}\` pr ${v} 9 --subject x`],
    ['a quoted shell parameter', (p, v) => `"\${${p}}" pr ${v} 9 -t x`],
  ]
  for (const [what, shape] of SHAPES) {
    probes.push([`program class: ${what} of every program expression is a merge call, refused at its line`,
      PROGRAMS.every((p) => ((r) => r.length === 1 && r[0].includes('tools/x:1:'))(wr(`${shape(p, 'merge')}\n`)))])
    probes.push([`null control: ${what} of every program expression running pr view is not a merge call`,
      PROGRAMS.every((p) => !wr(`${shape(p, 'view')}\n`).length)])
  }
  probes.push(['an argv list broken between "pr" and "merge" is still a merge call', wr('cmd = ["gh", "pr",\n       "merge", n, "--subject", s]\n').length === 1])
  probes.push(["null control: a sibling argv in the call's own table is not the call's", !wr('for argv in ((["gh", "pr", "merge", "1"], False),\n             (["gh", "issue", "edit", "1", "--body", "x"], False)):\n').length])
  probes.push(['null control: a bracket in a quote, past an escaped quote, opens no command', !wr('x="\\"(" ; gh pr merge 9 --merge\necho --body\n').length])
  probes.push(['a bracket closed before the call on its line opens nothing: a --subject after "(cd repo) &&" is refused',
    wr('(cd repo) && gh pr merge 9 --merge --subject "Merge pull request #9 (x)"\n').length === 1])
  // A closer in the lead that no opener on the line matches -- a wrapped
  // parenthetical, a list marker, a case arm, an array closed on the call's line
  // -- closes no bracket of the call's: main's line guard refuses each (#2697).
  const md = (src) => guard([], { ...writers, 'tools/x.md': src })
  probes.push(['a closer in the lead with no opener on its line does not end the call: a wrapped parenthetical\'s --subject is refused, at its line',
    ((r) => r.length === 1 && r[0].includes('tools/x.md:2:'))(md('Merge it by hand (the train is\ndown) with `gh pr merge 9 --subject x`.\n'))])
  probes.push(['the same for a list marker, a case arm and a shell array closed on the call\'s line', [
    '1) gh pr merge 9 --subject x\n', ':) gh pr merge 9 -t x\n', 'case $m in\n  *) gh pr merge 9 --subject x ;;\nesac\n',
    'case $m in\n[0-9]*) gh pr merge 9 -t x ;;\nesac\n', 'x=(\n a\n); gh pr merge 9 --subject x\n'].every((t) => wr(t).length === 1)])
  probes.push(["null control: a closer in the lead before a merge with no subject, and a later line's flag, are not the call's",
    !md('Merge it by hand (the train is\ndown) with `gh pr merge 9 --squash`,\nthen `gh pr edit 9 --title t`.\nnever) gh pr merge 9 ;;\ny) gh pr edit 9 --title t ;;\n').length])
  probes.push(['every merge call in a file is read: a --subject on the second is refused, at its line', ((r) => r.length === 1 && r[0].includes('tools/x:2:'))(
    wr('gh pr merge 1 --merge\ngh pr merge 2 --merge --subject "Merge pull request #2 (x)"\n'))])
  probes.push(["null control: a quote opened in a comment ends with its line, so the next statement's flag is not the call's",
    !wr('run(["gh", "pr", "merge", n,  # it\'s\n    "--merge"])\nother(["--subject", s])\n').length])
  // A Python triple-quoted string is one quote, whose line ends are its own; a
  // blank line inside a Python or JS bracket is nothing to the language.
  const py = (src) => guard([], { ...writers, 'tools/x.py': src })
  probes.push(['a GraphQL merge in a triple-quoted string opened on its line is refused, its commitHeadline on a later line',
    py('Q = """mutation { mergePullRequest(input: {\n  commitHeadline: "x"\n}) { id } }"""\n').length === 1])
  probes.push(['a quote mark inside a triple-quoted string does not close it: a commitHeadline past it is refused',
    py('Q = """mutation { mergePullRequest(input: {pullRequestId: "x",\n  commitHeadline: "y"}) { id } }"""\n').length === 1])
  probes.push(['null control: the same triple-quoted merge with no subject passes, and the next statement is not its own',
    !py('Q = """mutation { mergePullRequest(input: {\n  pullRequestId: "x"\n}) { id } }"""\nother(commit_title=x)\n').length])
  probes.push(['a blank line inside a Python argv does not end the call: its --subject is refused',
    py('run(["gh", "pr", "merge", n,\n\n    "--subject", "x"])\n').length === 1])
  probes.push(['null control: a blank line inside a bracket in a shell or prose file still ends the call',
    !wr('run(["gh", "pr", "merge", n,\n\n    "--subject", "x"])\n').length])
  // R10-MERGE-SUBJECT-CASEARM's routed spellings: a blank line between the
  // bracket and `pr` in a Python or JS argv, and a closer in a JS block comment
  // past `merge`. Each is one merge call whose subject is refused; with `view`
  // none is.
  const ROUTED = [
    ['a blank line in a Python argv before "pr"', 'tools/x.py', (v) => `run([\n    "gh",\n\n    "pr", "${v}", n,\n    "--subject", s])\n`],
    ['a blank line in a JS argv before "pr"', 'tools/x.mjs', (v) => `execFileSync('gh', [\n\n  'pr', '${v}', n,\n  '--subject', s])\n`],
    ['a closer in a JS block comment after "merge"', 'tools/x.mjs', (v) => `execFileSync('gh', ['pr', '${v}', n, /* ) */ '--subject', s])\n`],
  ]
  for (const [what, f, src] of ROUTED) {
    probes.push([`extent: ${what} is one call, its subject refused`, guard([], { ...writers, [f]: src('merge') }).length === 1])
    probes.push([`null control: ${what} running pr view is not a merge call`, !guard([], { ...writers, [f]: src('view') }).length])
  }
  // The Python and JS read from the file's start opens nothing a closed group, a
  // block comment or a template literal above the call holds, so a call in no
  // bracket of its own ends with its line and the next statement's flag is not
  // the call's.
  const after = (q) => `${q}cmd = "gh pr merge 9"\nother("--subject", s)\n`
  probes.push(['null control: a bracket group closed above a blank line, in a Python or JS file, opens nothing',
    ['tools/x.py', 'tools/x.mjs'].every((f) => !guard([], { ...writers, [f]: after('x = (\n  1,\n)\n\n') }).length)])
  probes.push(['null control: a bracket in a JS block comment above the call opens nothing',
    !guard([], { ...writers, 'tools/x.mjs': after('/* see the\n   note ( */\n\n') }).length])
  probes.push(['null control: a bracket in a JS template literal, on its first line or a later one, opens nothing',
    !guard([], { ...writers, 'tools/x.mjs': after('x = `a (b`\n\n') }).length && !guard([], { ...writers, 'tools/x.mjs': after('x = `a\n(b`\n\n') }).length])
  // The file's start is read only where the statement opens no bracket: a regex
  // literal holding a backtick above an argv wrapped after its program moves
  // nothing of the call the statement's own bracket holds, as at main.
  // The rest of the lexer class the matrix in r10_merge_subject_argv_seam.mjs
  // enumerates: a closer in a slot holding the string's own quote or a nested
  // template, and in a regex literal or its class, after `merge`.
  const LEXED = [
    ['an f-string slot holding its own quote', 'tools/x.py', (v) => `run(["gh", "pr", "${v}", n, f"{d[")"]}",\n    "--subject", s])\n`],
    ['a template slot holding a template', 'tools/x.mjs', (v) => "execFileSync('gh', ['pr', '" + v + "', n, `${f(`)`)}`,\n  '--subject', s])\n"],
    ['a template slot holding an object literal and a template', 'tools/x.mjs', (v) => "execFileSync('gh', ['pr', '" + v + "', n, `${ {a: 1}[`)`] }`,\n  '--subject', s])\n"],
    ['a regex literal', 'tools/x.mjs', (v) => `execFileSync('gh', ['pr', '${v}', n, /\\)/,\n  '--subject', s])\n`],
    ['a regex class holding a slash', 'tools/x.mjs', (v) => `execFileSync('gh', ['pr', '${v}', n, /[/)]/,\n  '--subject', s])\n`],
    ['an escaped shell closer', 'tools/x.sh', (v) => `gh pr ${v} 9 \\) --subject x\n`],
    ['a shell command substitution in a double quote, holding its quote', 'tools/x.sh', (v) => `gh pr ${v} 9 "$(echo ")")" --subject x\n`],
    ['a shell backtick substitution', 'tools/x.sh', (v) => `gh pr ${v} 9 \`echo )\` --subject x\n`],
  ]
  for (const [what, f, src] of LEXED) {
    probes.push([`lexer: a closer in ${what} after "merge" does not end the call, its subject refused`, guard([], { ...writers, [f]: src('merge') }).length === 1])
    probes.push([`null control: ${what} running pr view is not a merge call`, !guard([], { ...writers, [f]: src('view') }).length])
  }
  probes.push(['null control: a division is no regex literal, and an f-string\'s {{ opens no slot, so the next statement\'s flag is not the call\'s',
    !guard([], { ...writers, 'tools/x.mjs': 'x = (a / b) / c\ncmd = "gh pr merge 9"\nother("--subject", s)\n' }).length
    && !guard([], { ...writers, 'tools/x.py': 'x = f"{{ ("\ncmd = "gh pr merge 9"\nother("--subject", s)\n' }).length])
  probes.push(['a backslash continuation outside a bracket, in a Python or JS file, continues the call: its --subject is refused',
    ['tools/x.py', 'tools/x.mjs'].every((f) => guard([], { ...writers, [f]: 'cmd = "gh pr merge 9 " \\\n    "--subject x"\n' }).length === 1)])
  probes.push(['a shell parameter default is a word, not a slot: a closer in it, in a double quote, does not end the call',
    guard([], { ...writers, 'tools/x.sh': 'gh pr merge 9 "${x:-)}" --subject x\n' }).length === 1])
  probes.push(['null control: a shell backtick ends with its line, and an escaped line end still continues the call',
    !guard([], { ...writers, 'tools/x.md': 'a `b\nc` (d\ngh pr merge 9\n--subject x\n' }).length
    && guard([], { ...writers, 'tools/x.sh': 'gh pr merge 9 \\\n  --subject x\n' }).length === 1])
  probes.push(['null control: a template slot holds its line ends and its own braces, so a bracket in or after it opens nothing',
    !guard([], { ...writers, 'tools/x.mjs': 'x = `${\n  y\n}(`\ncmd = "gh pr merge 9"\nother("--subject", s)\n' }).length
    && !guard([], { ...writers, 'tools/x.mjs': 'x = `${ {a: 1}.a }`\ncmd = "gh pr merge 9"\nother("--subject", s)\n' }).length])
  probes.push(['a prose parenthesis left open above a blank line opens nothing for a shell or prose call: its --subject is refused',
    ['tools/x.md', 'tools/x.sh'].every((f) => guard([], { ...writers, [f]: 'Merge it by hand (see the note\n\ngh pr merge 9 --subject x\n' }).length === 1)])
  probes.push(['a lexer state carried from the file start does not move a call its statement\'s bracket holds: its --subject is refused',
    guard([], { ...writers, 'tools/x.mjs': "const r = /`/\n\nexecFileSync('gh', [\n  'pr', 'merge', n,\n  '--subject', s])\n" }).length === 1
    && guard([], { ...writers, 'tools/x.py': 'x = \'\'\'a\n\nrun(["gh",\n  "pr", "merge", n,\n  "--subject", s])\n' }).length === 1])
  probes.push(['a merge_pull_request call whose commit_title is on a later line is refused', wr('merge_pull_request(\n  owner, repo,\n  commit_title=t)\n').length === 1])
  probes.push(['null control: a split merge call with no subject passes, and a flag on the next command is not the call\'s',
    !wr('self.run(["gh", "pr", "merge", n, "--merge",\n         "--match-head-commit", h])\n').length && !wr('gh pr merge 9 --merge\necho --body\n').length
    && !wr('gh pr merge 9 --merge \\\n  --match-head-commit h\n\nprint("--subject")\n').length
    && !wr('Merge grant: merge_pull_request (merge commit, never squash\n\n-b and --body are the body flags.\n').length])
  probes.push(['a merge call that passes commit_title is refused', guard([], { ...writers, 'tools/x.js': 'merge_pull_request with commit_title Merge pull request #9\n' }).length === 1])
  // The bracket a call opens in may stand lines before `pr`: an argv wrapped
  // after its program, and one exploded one element per line (black's and
  // prettier's shape), in each file kind. Each must be refused; a sibling argv
  // of an enclosing table on earlier or later lines is not the call's.
  const kinds = (src) => ['tools/x.py', 'tools/x.mjs', 'tools/x.sh'].map((f) => guard([], { ...writers, [f]: src }).length)
  const WRAPPED = [
    ['an argv wrapped after its program', 'subprocess.run(["gh",\n               "pr", "merge", str(n), "--squash",\n               "--subject", s], check=True)\n'],
    ['an argv wrapped after a variable program', 'run([GH,\n     "pr", "merge", str(n),\n     "--subject", s])\n'],
    ['an exploded argv', 'run([\n    "gh",\n    "pr",\n    "merge",\n    str(n),\n    "--subject",\n    s,\n])\n'],
    ['an exploded JS argv', "execFileSync('gh', [\n  'pr',\n  'merge',\n  String(n),\n  '--subject',\n  s,\n])\n"],
    ['an exploded call of separate arguments', 'os.spawnlp(\n    os.P_WAIT,\n    "gh",\n    "gh",\n    "pr",\n    "merge",\n    n,\n    "-t",\n    s,\n)\n'],
  ]
  for (const [what, src] of WRAPPED) probes.push([`extent: ${what} is one call in every file kind, its subject refused`, kinds(src).every((k) => k === 1)])
  probes.push(['null control: a sibling argv of an enclosing table on earlier lines is not the call\'s',
    kinds('TABLE = [\n    ["gh", "issue", "edit", "1", "--body", "x"],\n    ["gh",\n     "pr", "merge", "1"],\n]\n').every((k) => k === 0)
    && kinds('for argv in (["gh",\n              "pr", "merge", "1"],\n             ["gh", "issue", "edit", "1", "--body", "x"]):\n').every((k) => k === 0)])
  probes.push(['null control: the wrapped and exploded argv with no subject pass',
    kinds('subprocess.run(["gh",\n               "pr", "merge", str(n), "--squash"],\n              check=True)\nother("--subject", s)\n').every((k) => k === 0)
    && kinds('run([\n    "gh",\n    "pr",\n    "merge",\n    str(n),\n])\nother("--subject", s)\n').every((k) => k === 0)])
  // An option value between `pr` and `merge` is one expression of any shape --
  // a subscript, a call, a prefixed string, adjacent shell words -- and a gap
  // may hold a comment or join two adjacent string literals.
  const EXPRESSION_GAPS = [
    ['a subscript value', (v) => `run(["gh", "pr", "-R", cfg["repo"], "${v}", n, "--subject", s])\n`],
    ['an environment subscript value', (v) => `run(["gh", "pr", "--repo", os.environ["REPO"], "${v}", n, "-t", s])\n`],
    ['an f-string value', (v) => `run(["gh", "pr", "-R", f"{owner}/{repo}", "${v}", n, "-t", s])\n`],
    ['an indexed value', (v) => `run(["gh", "pr", "-R", REPOS[0], "${v}", n, "-t", s])\n`],
    ['a call value', (v) => `run(["gh", "pr", "-R", join(o, r), "${v}", n, "-t", s])\n`],
    ['a JS subscript value', (v) => `execFileSync('gh', ['pr', '-R', cfg['repo'], '${v}', n, '-t', s])\n`],
    ['adjacent shell words as one value', (v) => `gh pr -R "$O"/"$R" ${v} 9 -t x\n`],
    ['a Python comment between the words', (v) => `run(["gh", "pr",  # the ${v === 'merge' ? 'call' : 'view'}\n     "${v}", n, "--subject", s])\n`],
    ['a JS block comment between the words', (v) => `execFileSync('gh', ['pr', /* c */ '${v}', n, '-t', s])\n`],
    ['adjacent string literals across the words', (v) => `os.system("gh pr " "${v} 9 --subject x")\n`],
  ]
  for (const [what, src] of EXPRESSION_GAPS) {
    probes.push([`gap: ${what} is still a merge call, refused at its line`, ((r) => r.length === 1 && r[0].includes('tools/x:1:'))(wr(src('merge')))])
    probes.push([`null control: ${what} running pr view is not a merge call`, !wr(src('view')).length])
  }
  // A comment is prose to the extent's two reads, by the file's language; a
  // line end resets a quote there except a Python triple quote's.
  const in_ = (f, src) => guard([], { ...writers, [f]: src }).length
  probes.push(['null control: a parenthesis in a comment line opens no call, in a shell or Python file',
    !in_('tools/x.sh', '# see (the note\ngh pr merge 9 --merge\necho --body\n') && !in_('tools/x.py', '# see (the note\nrun(["gh", "pr", "merge", n])\nother("--subject", s)\n')])
  probes.push(['a closing bracket in a comment inside the argv does not end the call: its --subject is refused',
    in_('tools/x.py', 'run(["gh",  # the program)\n     "pr", "merge", n, "--subject", s])\n') === 1])
  probes.push(["a Python comment needs no space before its '#': a bracket in it does not end the call",
    in_('tools/x.py', 'run(["gh", "pr",#)\n     "merge", n, "--subject", s])\n') === 1])
  probes.push(["a JS line comment's bracket does not end the call: its --subject is refused",
    in_('tools/x.mjs', "execFileSync('gh', ['pr', // the call)\n  'merge', n, '--subject', s])\n") === 1])
  probes.push(['a prose apostrophe on an earlier line ends with its line: the wrapped argv after it is still read',
    in_('tools/x.md', "Don't\nrun([\"gh\",\n     \"pr\", \"merge\", n,\n     \"--subject\", s])\n") === 1])
  probes.push(["a Python triple quote's line end is the string's: a bracket in it does not close the argv",
    in_('tools/x.py', 'x = ["""a\n)""", "gh",\n     "pr", "merge", n,\n     "--subject", s]\n') === 1])
  probes.push(["null control: a prose apostrophe's quote ends with its line, so a bracket it would hide closes the call",
    !in_('tools/x.md', "gh pr merge 9 --merge (don't\nwait) and\n--subject x\n")])
  probes.push(["null control: a shell '#' inside a word opens no comment, so ${#a[@]} leaves no bracket open",
    !in_('tools/x.sh', 'n=${#a[@]}\ngh pr merge 9 --merge\necho --body\n')])
  probes.push(['an unquoted parameter value between "pr" and "merge" is still a merge call', in_('tools/x.sh', 'gh pr -R $REPO merge 9 -t x\n') === 1])
  probes.push(['a scan that finds no merge call is refused', guard([], { 'x/merge.sh': 'echo merged\n' }).length === 1])
  // The walk itself, on a real repository: a recarried branch's own
  // `Merge origin/main into <branch>` is not main's, a hand subject on main is.
  const repo = fs.mkdtempSync(path.join(ROOT, '.agreement-git-'))
  try {
    // Built by tests/throwaway_git.py, the one way a tracked script makes a
    // throwaway repository (its --check refuses a raw one): auto-maintenance
    // off in the environment it returns and in the repository's own config.
    const env = JSON.parse(execFileSync('python3', ['-I', '-c',
      'import json, sys; sys.path.insert(0, sys.argv[2]); from throwaway_git import throwaway_git_init; print(json.dumps(throwaway_git_init(sys.argv[1], "-q")))',
      repo, path.dirname(at('tests/throwaway_git.py'))], { encoding: 'utf8' }))
    const rg = (args) => execFileSync('git', args, { cwd: repo, encoding: 'utf8', env })
    const T = execFileSync('git', ['mktree'], { cwd: repo, input: '', encoding: 'utf8', env }).trim()
    const ct = (msg, ...parents) => execFileSync('git', ['commit-tree', T, ...parents.flatMap((x) => ['-p', x]), '-m', msg], { cwd: repo, encoding: 'utf8', env }).trim()
    const c0 = ct('cutoff'); const side = ct('side', c0)
    const m1 = ct('Merge pull request #1 from t/a', c0, side)
    const b1 = ct('work', c0); const b2 = ct('Merge origin/main into fix/x', b1, m1)
    const at_ = (head, main) => { rg(['update-ref', 'refs/heads/x', head]); rg(['symbolic-ref', 'HEAD', 'refs/heads/x']); rg(['update-ref', 'refs/remotes/origin/main', main]) }
    const walk = () => { const r = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }; mergeSubjectGuard(r, null, Object.keys(writers), (f) => writers[f], rg, c0); return r.refused }
    at_(b2, m1)
    probes.push(["a recarried branch's own `Merge origin/main into <branch>` is not judged", !walk().length])
    const m2 = ct('Merge pull request #2 (custom)', m1, side); const b3 = ct('Merge origin/main into fix/x', b2, m2)
    at_(b3, m2)
    const r3 = walk()
    probes.push(['a hand subject on main is refused from a recarried branch, and only it', r3.length === 1 && r3[0].startsWith(`merge-subject-pr ${m2.slice(0, 9)} `)])
    at_(m2, m2)
    const only = (r, sha) => r.length === 1 && r[0].startsWith(`merge-subject-pr ${sha.slice(0, 9)} `)
    probes.push(["a hand subject is refused on main's own push run", only(walk(), m2)])
    // With no origin/main ref the walk falls back to HEAD and judges every
    // first-parent merge there, so a hand subject on HEAD's line is refused.
    rg(['update-ref', '-d', 'refs/remotes/origin/main'])
    probes.push(['with no origin/main ref the walk falls back to HEAD and refuses a hand subject there', only(walk(), m2)])
    // headHistory() over real commits (AN ENTRY BEFORE ITS SECOND READER):
    // zz2.mjs is held, then leaves as the clause lands, and HEAD is 8 days on.
    const blob = (text) => execFileSync('git', ['hash-object', '-w', '--stdin'], { cwd: repo, input: text, encoding: 'utf8', env }).trim()
    const tree = (p, b) => execFileSync('git', ['mktree'], { cwd: repo, input: `100644 blob ${b}\t${p}\n`, encoding: 'utf8', env }).trim()
    const dated = (t, tr, ...ps) => execFileSync('git', ['commit-tree', tr, ...ps.flatMap((x) => ['-p', x]), '-m', 'h'], { cwd: repo, encoding: 'utf8', env: { ...env, GIT_COMMITTER_DATE: `@${t} +0000` } }).trim()
    const regText = 'x (awaits zz2.mjs)\n'; const reg = tree('reg.mjs', blob(regText)); const t0 = 1700000000
    const h1 = dated(t0, tree('zz2.mjs', blob('const ZZ = 1\n'))); const h2 = dated(t0 + 86400, reg, h1); const h3 = dated(t0 + 9 * 86400, reg, h2)
    at_(h3, h3)
    const hh = headHistory(rg, 'reg.mjs', () => regText)
    probes.push(['headHistory over real commits: a path HEAD once held names the commit that last touched it; one never held is null',
      hh.existed('zz2.mjs') === rg(['rev-parse', '--short', h2]).trim() && hh.existed('never.mjs') === null && hh.shallow() === false])
    probes.push(["headHistory over real commits: a clause's age is HEAD's committer date less the date it landed on, in days; one HEAD does not hold has none", hh.days('(awaits zz2.mjs)') === 8 && Number.isNaN(hh.days('(awaits other.mjs)'))])
    probes.push(['headHistory over real commits: the registry is own only while it is byte-equal to HEAD\'s', hh.own() && !headHistory(rg, 'reg.mjs', () => 'y\n').own()])
    at_(dated(t0 + 10 * 86400, tree('reg.mjs', blob('x\n')), h3), h3)
    probes.push(['headHistory over real commits: a clause HEAD dropped is not dated by the commit that dropped it', Number.isNaN(hh.days('(awaits zz2.mjs)'))])
    fs.writeFileSync(path.join(repo, '.git', 'shallow'), `${h2}\n`)
    probes.push(['headHistory over real commits: a shallow history reads shallow', hh.shallow() === true])
  } finally { fs.rmSync(repo, { recursive: true, force: true }) }
  const disc = (files, registry) => {
    const r = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }
    discovery(r, Object.keys(files), (f) => files[f], registry, [])
    return r
  }
  const g = 'const A = /^some-shared-grammar-(\\d+)-x$/\n'
  probes.push(['a grammar in two files and unregistered is found', disc({ 'a.mjs': g, 'b.mjs': g }, {}).unregistered.length === 1])
  probes.push(['a registered grammar passes', !disc({ 'a.mjs': g, 'b.mjs': g }, { 'some-shared-grammar-(\\d+)-x': 'identical:synthetic' }).unregistered.length])
  probes.push(['a grammar in one file is not shared', !disc({ 'a.mjs': g, 'b.mjs': 'const B = 1\n' }, {}).unregistered.length])
  probes.push(['an entry that no longer spans two files is DEAD', disc({ 'a.mjs': g, 'b.mjs': 'const B = 1\n' }, { 'some-shared-grammar-(\\d+)-x': 'identical:synthetic' }).dead.length === 1])
  probes.push(['a disposition of no known kind is refused', disc({ 'a.mjs': g, 'b.mjs': g }, { 'some-shared-grammar-(\\d+)-x': 'whatever' }).refused.length === 1])
  // Every spelling a second copy can be declared in (#4575).
  const PY_ONE = String.raw`import re
A = re.compile(r"^some-shared-grammar-(\d+)-x$")
`
  const found = (name, file, src) => {
    const r = disc({ 'a.py': PY_ONE, [file]: src }, {})
    probes.push([`a second copy ${name} is found unregistered`, r.unregistered.length === 1 && !r.refused.length])
  }
  found('as a module constant', 'b.py', String.raw`import re
P = r"some-shared-grammar-(\d+)-x"
B = re.compile(P)
`)
  found('as a function-local constant', 'b.py', String.raw`import re
def f(s):
    p = r"some-shared-grammar-(\d+)-x"
    return re.search(p, s)
`)
  found('through re.split', 'b.py', String.raw`import re
re.split(r"some-shared-grammar-(\d+)-x", "")
`)
  found('through re.subn', 'b.py', String.raw`import re
re.subn(r"some-shared-grammar-(\d+)-x", "", "")
`)
  found('as bytes', 'b.py', String.raw`import re
re.compile(rb"some-shared-grammar-(\d+)-x")
`)
  found('via import re as r', 'b.py', String.raw`import re as r
r.compile(r"some-shared-grammar-(\d+)-x")
`)
  found('via from re import compile', 'b.py', String.raw`from re import compile as c
c(pattern="some-shared-grammar-(\\d+)-x")
`)
  found('by implicit concatenation', 'b.py', String.raw`import re
re.compile(r"some-shared-"
           r"grammar-(\d+)-x")
`)
  found('by + of constants', 'b.py', String.raw`import re
H = "some-shared-"
re.compile(H + r"grammar-(\d+)-x")
`)
  found("by new RegExp('...')", 'b.mjs', String.raw`const B = new RegExp('some-shared-grammar-(\\d+)-x')
`)
  found('by RegExp of a const bound to String.raw', 'b.mjs', 'const P = String.raw`some-shared-grammar-(\\d+)-x`\nconst B = RegExp(P, \'g\')\n')
  found('by new RegExp of a template with no slot', 'b.mjs', 'const B = new RegExp(`some-shared-grammar-(\\\\d+)-x`)\n')
  const none = (name, files) => {
    const r = disc({ 'a.py': PY_ONE, ...files }, {})
    probes.push([`null control: ${name}`, !r.unregistered.length && !r.refused.length])
  }
  none('a constant imported from the other file counts one file', { 'b.py': 'import re\nfrom a import P\nre.compile(P)\n' })
  none('a name bound twice is not counted', { 'b.py': 'import re\nP = r"some-shared-grammar-(\\d+)-x"\nP = f()\nre.compile(P)\n' })
  none('an f-string is not counted', { 'b.py': 'import re\nre.compile(rf"some-shared-grammar-(\\d+)-x{1}")\n' })
  none('a grammar in a Python comment or docstring is not counted', { 'b.py': '"""re.compile(r"some-shared-grammar-(\\d+)-x")"""\n# re.compile(r"some-shared-grammar-(\\d+)-x")\n' })
  none('a new RegExp in a JS comment is not counted', { 'b.mjs': "// new RegExp('some-shared-grammar-(\\\\d+)-x')\n/* RegExp('some-shared-grammar-(\\\\d+)-x') */\n" })
  const badPy = disc({ 'a.py': PY_ONE, 'b.py': 'import re\ndef (:\n' }, {})
  probes.push(['an unparsable .py is refused, by name', badPy.refused.length === 1 && badPy.refused[0].includes('b.py')])
  const nopy = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }
  discovery(nopy, ['a.py'], () => PY_ONE, {}, [], null, 'no-such-interpreter')
  probes.push(['a Python extractor that does not run is refused', nopy.refused.length === 1 && nopy.refused[0].includes('no-such-interpreter')])
  probes.push(['a registry key matches a copy that escapes its slash or quote', ((r) => !r.unregistered.length && !r.dead.length)(
    disc({ 'a.mjs': 'const A = /some\\/shared-grammar-"x"/\n', 'b.py': 'import re\nre.compile("some/shared-grammar-\\"x\\"")\n' }, { 'some\\/shared-grammar-"x"': 'identical:synthetic' }))])
  // AN ENTRY BEFORE ITS SECOND READER. Each verdict is keyed on its message,
  // never a count alone. `h` is HEAD's history as headHistory() reads it.
  const discH = (files, registry, h) => {
    const r = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }
    discovery(r, Object.keys(files), (f) => files[f], registry, ['a-pair'], h)
    return r
  }
  const K = 'some-shared-grammar-(\\d+)-x'; const SOLE = 'tools/zz1.mjs'; const P = 'tools/zz2.mjs'
  const T1 = { [SOLE]: g, 'tools/other.mjs': 'const B = 1\n' }; const T2 = { ...T1, [P]: g }
  const HIST = { shallow: () => false, existed: () => null, days: () => 0, own: () => true }
  const AW = `identical:synthetic (awaits ${P})`
  const verdict = (r) => [...r.unregistered.map((x) => `UNREGISTERED ${x}`), ...r.dead.map((x) => `DEAD ${x}`), ...r.refused.map((x) => `REFUSED ${x}`)]
  const deadOnly = (r, msg) => !r.refused.length && !r.unregistered.length && r.dead.length === 1 && r.dead[0] === `SHARED_GRAMMARS ${JSON.stringify(K)} ${msg}`
  const ok = discH(T1, { [K]: AW }, HIST)
  probes.push(['a one-file entry awaiting a reader that never existed, inside the bound, is accepted', !verdict(ok).length && ok.note.includes(`discovery ${JSON.stringify(K)}: one file reads it, awaiting ${P}`)])
  probes.push(['a one-file entry with no clause still reads DEAD, message unchanged', deadOnly(discH(T1, { [K]: 'identical:synthetic' }, HIST), 'no longer spans two files')])
  probes.push(['a reader that left is not awaited: a clause naming a path HEAD once held reads DEAD',
    deadOnly(discH(T1, { [K]: AW }, { ...HIST, existed: (p) => (p === P ? 'abc1234' : null) }), `awaits ${P}, which existed at abc1234: a reader that left is not awaited`)])
  probes.push(['a clause naming a path in the tree that does not read the grammar reads DEAD',
    deadOnly(discH({ ...T1, [P]: 'const C = 2\n' }, { [K]: AW }, HIST), `awaits ${P}, which is in the tree and does not read its grammar`)])
  probes.push(['a clause naming a path discovery never reads reads DEAD',
    deadOnly(discH(T1, { [K]: 'identical:synthetic (awaits docs/x.md)' }, HIST), 'awaits docs/x.md, which is not a governance code path discovery reads')])
  probes.push(['a clause whose grammar no file reads reads DEAD',
    deadOnly(discH({ 'tools/other.mjs': 'const B = /an-unrelated-grammar-(\\d+)-y/\n' }, { [K]: AW }, HIST), `awaits ${P}, but no file reads its grammar`)])
  probes.push(['a clause on a disposition of no known kind reads DEAD',
    deadOnly(discH(T1, { [K]: `whatever (awaits ${P})` }, HIST), `awaits ${P}, but its disposition is no registered pair:, module:, identical: or not-a-concept:`)])
  probes.push(['a clause on a pair: that is not registered reads DEAD',
    deadOnly(discH(T1, { [K]: `pair:no-such-pair (awaits ${P})` }, HIST), `awaits ${P}, but its disposition is no registered pair:, module:, identical: or not-a-concept:`)])
  probes.push(['on a shallow history the clause reads DEAD, never accepted',
    deadOnly(discH(T1, { [K]: AW }, { ...HIST, shallow: () => true }), `awaits ${P}, but HEAD's history is shallow, so whether ${P} ever existed is unknowable`)])
  probes.push(['a clause dated after HEAD reads DEAD: its age is unknowable, never 0',
    deadOnly(discH(T1, { [K]: AW }, { ...HIST, days: () => -1 }), `awaits ${P}, but its age is unknowable: HEAD's first-parent line does not date the clause, or dates it after HEAD`)])
  probes.push(['a clause past the bound reads DEAD on a registry HEAD commits',
    deadOnly(discH(T1, { [K]: AW }, { ...HIST, days: () => 8 }), `awaits ${P}, a clause 8.0 days old, past the 7-day bound: land the reader or drop the entry`)])
  const cure = discH(T1, { [K]: AW }, { ...HIST, days: () => 8, own: () => false })
  probes.push(['a clause past the bound is a note on a pull request that edits the registry, so dropping the entry is green', !verdict(cure).length && cure.note.includes(`discovery ${JSON.stringify(K)}: awaits ${P}; graded by a registry this tree edits, so main's push run decides its age`)])
  const spent = discH(T2, { [K]: AW }, { ...HIST, existed: () => 'abc1234', days: () => 99 })
  probes.push(['a spent clause at two files is a note, never a refusal', !verdict(spent).length && spent.note.includes(`discovery ${JSON.stringify(K)}: a second file reads it, so its (awaits ${P}) clause is spent: drop it`)])
  // THE TWO-PULL-REQUEST SEQUENCE (#3166's review): every step graded the way
  // CI grades it -- a pull request by its BASE's registry, main's push run by
  // its own. PR A lands the entry, PR B the second reader, PR D later removes
  // it. Returns each step whose verdict differs from the one it must read.
  const twoPr = (entry) => {
    const R2 = { [K]: entry }; const gone = { ...HIST, existed: (p) => (p === P ? 'abc1234' : null) }
    return [
      ['main1 push', T1, {}, HIST, []],
      ['PR A graded by main1', T1, {}, HIST, []],
      ['main2 push', T1, R2, HIST, []],
      ['PR B graded by main2', T2, R2, HIST, []],
      ['main3 push', T2, R2, gone, []],
      ['PR D graded by main3', T1, R2, gone, [`DEAD SHARED_GRAMMARS ${JSON.stringify(K)} ${entry.endsWith(`(awaits ${P})`) ? `awaits ${P}, which existed at abc1234: a reader that left is not awaited` : 'no longer spans two files'}`]],
    ].filter(([, t, r, h, want]) => JSON.stringify(verdict(discH(t, r, h))) !== JSON.stringify(want)).map(([n]) => n)
  }
  probes.push(['two pull requests: an awaiting entry lands before its reader, and every step reads what it must', !twoPr(AW).length])
  probes.push(['null: the same sequence with an entry naming no awaited reader is red at main2 push, and only there', JSON.stringify(twoPr('identical:synthetic')) === '["main2 push"]'])
  probes.push(['null: the reader PR without the entry on its base is UNREGISTERED', JSON.stringify(verdict(discH(T2, {}, HIST))) === JSON.stringify([`UNREGISTERED ${JSON.stringify(K)} in ${SOLE}, ${P}`])])
  const typo = (() => { try { execFileSync(process.execPath, [fileURLToPath(import.meta.url), '--only', 'discovry'], { stdio: 'pipe' }); return 0 } catch (e) { return e.status } })()
  probes.push(['a mistyped --only arm is refused, where it ran neither arm and printed ok', typo === 2])
  let bad = 0
  for (const [name, ok] of probes) { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${name}`); if (!ok) bad++ }
  console.log(`SELF-TEST ${probes.length - bad} of ${probes.length} probes held`)
  process.exit(bad ? 1 : 0)
}

async function main() {
  const argv = process.argv.slice(2)
  const pj = argv.indexOf('--py-json')
  if (pj >= 0) argv.splice(pj, 2)
  if (argv[0] === '--self-test') return selfTest()
  const only = argv[0] === '--only' ? argv[1] : null
  // field_coverage.mjs's own check: a mistyped arm ran neither and printed AGREEMENT ok (#5424)
  if (argv.length && !['pairs', 'discovery'].includes(only)) { console.error('usage: agreement.mjs [--only pairs|discovery | --self-test]'); process.exit(2) }
  const t0 = Date.now()
  const report = { divergent: [], unregistered: [], dead: [], refused: [], note: [] }
  if (!only || only === 'pairs') await pairsArm(report)
  if (!only || only === 'discovery') discovery(report)
  for (const x of report.note) console.log(`  ${x}`)
  for (const x of report.divergent) console.log(`  DIVERGENT     ${x}`)
  for (const x of report.unregistered) console.log(`  UNREGISTERED  ${x}`)
  for (const x of report.dead) console.log(`  DEAD          ${x}`)
  for (const x of report.refused) console.log(`  REFUSED       ${x}`)
  const bad = report.divergent.length + report.unregistered.length + report.dead.length + report.refused.length
  console.log(`RESULT divergent=${report.divergent.length} unregistered=${report.unregistered.length} dead=${report.dead.length} refused=${report.refused.length} seconds=${((Date.now() - t0) / 1000).toFixed(1)}`)
  console.log(bad ? 'AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered' : 'AGREEMENT ok')
  process.exit(bad ? 1 : 0)
}

main()
