#!/usr/bin/env python3
"""R10-MERGE-SUBJECT-HARDEN (#2697): the mutation table for the merge-subject guard.

    python3 dev/audit/harnesses/r10_merge_subject_mutants.py   (from the repository root)

Applies each string-replacement mutant to tools/policy/agreement.mjs, runs
`node tools/policy/agreement.mjs --self-test`, prints the summary and every FAIL,
and restores the file (commit first: the restore writes the text read at start).
M, X and Y rows mutate the call extent and the quote reader. T rows mutate the
triple quote, B the code-file test. R rows mutate each named part and sub-part of
MERGE_CALL and SUBJECT_ARG. L rows mutate the lead (the program position, read only
to anchor the line) and L5 the program read again. RV rows mutate each site a
shared part (GAP, OPTIONS) stands in, one site at a time. P rows mutate the statement
read the open bracket comes from (P1 restores the line-local scan, P5 the
re-read from the file start, P6 that re-read always, P7 in every kind). C rows mutate the
comment reader, J rows the JS block comment, template literal, slot and regex literal. F rows mutate the
f-string slot, S rows the shell backtick, escape and `$(` slot. G rows mutate GAP's comment and literal-join arms. K rows mutate the skip
of a closer in the lead that matches nothing on its line. A survivor prints
`N of N` and no FAIL. Expected survivors: Y9, Y10, each dispositioned in the
PR body. A `NOT APPLIED` line means the mutated text moved.
"""
import pathlib
import subprocess
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mutant_guard  # noqa: E402 -- restores the mutated file on a kill and refuses a leftover mutant

p = pathlib.Path('tools/policy/agreement.mjs')
mutant_guard.arm(['tools/policy/agreement.mjs'])
orig = p.read_text()
M = {
'M1 title arm end-anchor':(r"/^\S(?:.*\S)? \(#[1-9]\d*\)$/",r"/\(#\d+\)$/"),
'M2 number \\d+':(r"\(#[1-9]\d*\)$/]",r"\(#\d+\)$/]"),
'M3 extent ends every line':("      if (b < 0 && !depth && text[i - 1] !== '\\\\') return text.slice(start, i)\n","      return text.slice(start, i)\n"),
'M4 backslash ignored':("&& text[i - 1] !== '\\\\')", ")"),
'M5 depth ignored at line end':("if (b < 0 && !depth && text","if (b < 0 && text"),
'M6 blank-line end deleted':("      if (kind === 'sh' && !text.slice(i + 1, next < 0 ? text.length : next).trim()) return text.slice(start, i)\n",''),
'M7 enclosing close not end':("&& --depth < 0) {","&& --depth < -99) {"),
'K1 a closer in the lead ends the call (the skip deleted)':("      if (i < at) { depth = 0; continue }\n",""),
'K2 a closer in the lead skipped, its depth kept':("if (i < at) { depth = 0; continue }","if (i < at) continue"),
'M8 start always line start':("const start = b < 0 ? ls : b","const start = ls"),
'M10 quotes not read':('  if (c === \'"\' || c === "\'") {\n','  if (false) {\n'),
'M11 escapes not read':("    if (c === '\\\\') { st.esc = true; return 1 }\n",''),
'M12 blank-line state reset removed':("      st = fresh()\n      const next","      const next"),
'M13 pop on close before at removed':("    else if (')]}'.includes(c)) open.pop()\n",""),
'X1 backward quote skip':("    if (n) { i += n - 1; continue }\n    const e = commentEnd(kind, text, i)\n    if (e >= 0) { i = e - 1; continue }\n    if ('([{'.includes(c)) open.push(i)","    const e = commentEnd(kind, text, i)\n    if (e >= 0) { i = e - 1; continue }\n    if ('([{'.includes(c)) open.push(i)"),
'X2 forward quote skip':("    if (n) { i += n - 1; continue }\n    const e = commentEnd(kind, text, i)\n    if (e >= 0) { i = e - 1; continue }\n    if ('([{'.includes(c)) depth++","    const e = commentEnd(kind, text, i)\n    if (e >= 0) { i = e - 1; continue }\n    if ('([{'.includes(c)) depth++"),
'X3 push deleted':("open.push(i)","void 0"),
'X4 depth++ deleted':("if ('([{'.includes(c)) depth++","if ('([{'.includes(c)) {}"),
'X5 forward from open bracket':("start + (b < 0 ? 0 : 1)","start"),
'X6 first match only':("text.matchAll(new RegExp(MERGE_CALL.source, 'g'))","[text.match(MERGE_CALL)].filter(Boolean)"),
'Y1 close quote not cleared':("if (text.startsWith(st.q, i)) { const k = st.q.length; st.q = ''; st.f = false; return k }",'if (text.startsWith(st.q, i)) { const k = st.q.length; return k }'),
'Y2 line number off by one':("text.slice(0, m.index).split('\\n').length}","text.slice(0, m.index).split('\\n').length - 1}"),
'Y3 no line-end check for backslash nor open (always continue)':("      if (b < 0 && !depth && text[i - 1] !== '\\\\') return text.slice(start, i)\n",""),
'Y4 open.length ignored at line end':("if (b < 0 && !depth &&","if (!depth &&"),
'Y5 close ends extent at 0 not -1':("--depth < 0)","--depth < 1)"),
'Y7 ls off':("text.lastIndexOf('\\n', at - 1) + 1","0"),
'Y9 slice end exclusive at close':("return text.slice(start, i + 1)","return text.slice(start, i)"),
'Y10 blank-line return removed only text tail':("next < 0 ? text.length : next","next"),
'Y11 title space one -> any':(r"/^\S(?:.*\S)? \(#",r"/^\S(?:.*\S)?\s+\(#"),
'Y12 title leading \\S -> .':(r"/^\S(?:.*\S)? \(#",r"/^.(?:.*\S)? \(#"),
'R1 QUOTE: double quote only': ('const QUOTE = \'["\\\'`]\'', 'const QUOTE = \'["]\''),
'R2 GAP: the \\-newline continuation dropped':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`'),
'R3 GAP: the argv comma dropped':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|\\\\\\n|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`'),
'R18 merge_pull_request dropped': ('  String.raw`|merge_pull_request|mergePullRequest|\\/pulls\\/\\S+\\/merge\\b`)', '  String.raw`|mergePullRequest|\\/pulls\\/\\S+\\/merge\\b`)'),
'R19 mergePullRequest dropped': ('  String.raw`|merge_pull_request|mergePullRequest|\\/pulls\\/\\S+\\/merge\\b`)', '  String.raw`|merge_pull_request|\\/pulls\\/\\S+\\/merge\\b`)'),
'R20 the REST merge path dropped': ('  String.raw`|merge_pull_request|mergePullRequest|\\/pulls\\/\\S+\\/merge\\b`)', '  String.raw`|merge_pull_request|mergePullRequest`)'),
'R21 SUBJECT_ARG: short flags alone, no cluster': ('const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\\s"\'[,])(?:--(?:subject|title|body|body-file)(?=[\\s="\',\\]]|$)|-[mrsd]*[tbF])` +', 'const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\\s"\'[,])(?:--(?:subject|title|body|body-file)(?=[\\s="\',\\]]|$)|-[tbF](?=[\\s="\',\\]]|$))` +'),
'R22 SUBJECT_ARG: -d not a cluster flag': ('const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\\s"\'[,])(?:--(?:subject|title|body|body-file)(?=[\\s="\',\\]]|$)|-[mrsd]*[tbF])` +', 'const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\\s"\'[,])(?:--(?:subject|title|body|body-file)(?=[\\s="\',\\]]|$)|-[mrs]*[tbF])` +'),
'R23 SUBJECT_ARG: -F dropped from the short flags': ('const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\\s"\'[,])(?:--(?:subject|title|body|body-file)(?=[\\s="\',\\]]|$)|-[mrsd]*[tbF])` +', 'const SUBJECT_ARG = new RegExp(String.raw`(?:^|[\\s"\'[,])(?:--(?:subject|title|body|body-file)(?=[\\s="\',\\]]|$)|-[mrsd]*[tb])` +'),
'R24 SUBJECT_ARG: commitHeadline/commitBody dropped': ('  String.raw`|\\bcommit_(?:title|message)\\b|\\bcommit(?:Headline|Body)\\b`)', '  String.raw`|\\bcommit_(?:title|message)\\b`)'),
'R25 GAP: whitespace narrowed to one literal space':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?: |\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`'),
'R26 GAP: one separator only, no run':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])`'),
'T1 triple quote not one mark':("    st.q = text.startsWith(c.repeat(3), i) ? c.repeat(3) : c\n","    st.q = c\n"),
'T2 a line end inside a triple quote ends the call':('      if (spansLines(st)) continue\n',''),
'B1 a blank line ends a bracketed call in every file':("    const text = read(f); const kind = /\\.py$/.test(f) ? 'py' : /\\.(mjs|js|cjs)$/.test(f) ? 'js' : 'sh'","    const text = read(f); const kind = 'sh'"),
'Y6 calls.push deleted':('      calls.push(f)\n', ''),
'R4 word: the end-of-word lookahead dropped':('const word = (w) => `${QUOTE}?(?<![\\\\w$./-])${w}${QUOTE}?(?![\\\\w-])`', 'const word = (w) => `${QUOTE}?(?<![\\\\w$./-])${w}${QUOTE}?`'),
'R4a word: the start-of-word lookbehind dropped':('const word = (w) => `${QUOTE}?(?<![\\\\w$./-])${w}${QUOTE}?(?![\\\\w-])`', 'const word = (w) => `${QUOTE}?${w}${QUOTE}?(?![\\\\w-])`'),
'R5 word: the opening quote dropped':('const word = (w) => `${QUOTE}?(?<![\\\\w$./-])${w}${QUOTE}?(?![\\\\w-])`', 'const word = (w) => `(?<![\\\\w$./-])${w}${QUOTE}?(?![\\\\w-])`'),
'R6 word: the closing quote dropped':('const word = (w) => `${QUOTE}?(?<![\\\\w$./-])${w}${QUOTE}?(?![\\\\w-])`', 'const word = (w) => `${QUOTE}?(?<![\\\\w$./-])${w}(?![\\\\w-])`'),
'R7 OPTIONS: no option between words':('const OPTIONS = `(?:${GAP}${option(GAP)})*`', "const OPTIONS = ''"),
'R8 OPTION: the separate value dropped':('const option = (gap) => String.raw`${QUOTE}?--?[A-Za-z][\\w-]*(?:=${VALUE}?)?${QUOTE}?(?:${gap}${VALUE})?`', 'const option = (gap) => String.raw`${QUOTE}?--?[A-Za-z][\\w-]*(?:=${VALUE}?)?${QUOTE}?`'),
'R9 OPTION: the =value dropped':('const option = (gap) => String.raw`${QUOTE}?--?[A-Za-z][\\w-]*(?:=${VALUE}?)?${QUOTE}?(?:${gap}${VALUE})?`', 'const option = (gap) => String.raw`${QUOTE}?--?[A-Za-z][\\w-]*${QUOTE}?(?:${gap}${VALUE})?`'),
'R10 OPTION: long options only':('const option = (gap) => String.raw`${QUOTE}?--?[A-Za-z][\\w-]*(?:=${VALUE}?)?${QUOTE}?(?:${gap}${VALUE})?`', 'const option = (gap) => String.raw`${QUOTE}?--[A-Za-z][\\w-]*(?:=${VALUE}?)?${QUOTE}?(?:${gap}${VALUE})?`'),
'R11 VALUE: the double-quoted run dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11a VALUE: the single-quoted run dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11b VALUE: a quoted run may hold no whitespace':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\s]*"|\'[^\'\\s]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11c VALUE: the bare part dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(]))+`'),
'R11d VALUE: the slot dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11e SLOT: the braced slot dropped':('const SLOT = String.raw`\\$?\\{[^{}\\n]*\\}|\\$\\([^()\\n]*\\)`', 'const SLOT = String.raw`\\$\\([^()\\n]*\\)`'),
'R11f SLOT: the command substitution dropped':('const SLOT = String.raw`\\$?\\{[^{}\\n]*\\}|\\$\\([^()\\n]*\\)`', 'const SLOT = String.raw`\\$?\\{[^{}\\n]*\\}`'),
'L1 LEAD dropped: the line is the line of pr':('const LEAD = String.raw`([^\\s,([{]+(?:${LINE_GAP}${option(LINE_GAP)})*${LINE_GAP})?`', "const LEAD = '()?'"),
'L2 LEAD gap crosses a bare line end':('const LEAD = String.raw`([^\\s,([{]+(?:${LINE_GAP}${option(LINE_GAP)})*${LINE_GAP})?`', 'const LEAD = String.raw`([^\\s,([{]+(?:${GAP}${option(GAP)})*${GAP})?`'),
'L3 LINE_GAP: the continuation dropped':('const LINE_GAP = String.raw`(?:[^\\S\\n]|\\\\\\n|,)+`', 'const LINE_GAP = String.raw`(?:[^\\S\\n]|,)+`'),
'L4 the extent opens at the lead, not at pr':("callExtent(text, m.index + (m[1] || '').length, kind)",'callExtent(text, m.index, kind)'),
'L5 the program read again (gh by name only)':("const MERGE_CALL = new RegExp(`${LEAD}${word('pr')}${OPTIONS}${GAP}${word('merge')}` +", "const MERGE_CALL = new RegExp(`(gh${LINE_GAP})${word('pr')}${OPTIONS}${GAP}${word('merge')}` +"),
'RV2 GAP narrowed at pr->merge':("const MERGE_CALL = new RegExp(`${LEAD}${word('pr')}${OPTIONS}${GAP}${word('merge')}` +", "const MERGE_CALL = new RegExp(`${LEAD}${word('pr')}${OPTIONS}\\\\s+${word('merge')}` +"),
'RV5 no options between pr and merge':("const MERGE_CALL = new RegExp(`${LEAD}${word('pr')}${OPTIONS}${GAP}${word('merge')}` +", "const MERGE_CALL = new RegExp(`${LEAD}${word('pr')}${GAP}${word('merge')}` +"),
'T3 a triple quote closed by one quote mark':("if (text.startsWith(st.q, i)) { const k = st.q.length; st.q = ''; st.f = false; return k }","if (c === st.q[0]) { const k = st.q.length; st.q = ''; st.f = false; return k }"),
'R11g VALUE: the bracketed subscript dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11h VALUE: the call arguments dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11i VALUE: a lone $ dropped':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|[^\\s,\'"${\'`\'}()[\\]{}$])+`'),
'R11j VALUE: one part only, no run':('const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])+`','const VALUE = String.raw`(?:"[^"\\n]*"|\'[^\'\\n]*\'|${\'`\'}[^${\'`\'}\\n]*${\'`\'}|${SLOT}|\\[[^[\\]\\n]*\\]|\\([^()\\n]*\\)|\\$(?![{(])|[^\\s,\'"${\'`\'}()[\\]{}$])`'),
'G1 GAP: the line comment dropped':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|\\\\\\n|,|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`'),
'G2 GAP: the JS line comment dropped':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|\\\\\\n|,|#[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`'),
'G3 GAP: the block comment dropped':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`'),
'G4 GAP: the adjacent-literal join dropped':('const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/|["\'${\'`\'}][^\\S\\n]*["\'${\'`\'}])+`','const GAP = String.raw`(?:\\s|\\\\\\n|,|(?:#|\\/\\/)[^\\n]*\\n|\\/\\*[\\s\\S]*?\\*\\/)+`'),
'P1 the open bracket read on the line of pr only (the line-local scan)':("  let b = openAt(text, ps, at, kind)\n  if (b < 0 && kind !== 'sh' && ps > 0) b = openAt(text, 0, at, kind)\n","  const b = openAt(text, ls, at, kind)\n"),
'P5 no Python or JS re-read from the file start':("  if (b < 0 && kind !== 'sh' && ps > 0) b = openAt(text, 0, at, kind)\n",''),
'P6 a Python or JS open bracket read from the file start always':("  let b = openAt(text, ps, at, kind)\n  if (b < 0 && kind !== 'sh' && ps > 0) b = openAt(text, 0, at, kind)\n","  let b = openAt(text, kind === 'sh' ? ps : 0, at, kind)\n"),
'P7 the file-start re-read in a shell or prose file too':("if (b < 0 && kind !== 'sh' && ps > 0)","if (b < 0 && ps > 0)"),
'P2 the statement start never moves back':('  for (let p; ps > 0 && (p','  for (let p; false && (p'),
'P3 the backward read resets no quote at a line end':("    if (c === '\\n' && !spansLines(st)) { st = fresh(); continue }\n",''),
'P4 the backward read resets a triple quote at a line end':("    if (c === '\\n' && !spansLines(st)) { st","    if (c === '\\n' && true) { st"),
'C1 the backward read skips no comment':("    const e = commentEnd(kind, text, i)\n    if (e >= 0) { i = e - 1; continue }\n    if ('([{'.includes(c)) open.push(i)","    if ('([{'.includes(c)) open.push(i)"),
'C2 the forward read skips no comment':("    const e = commentEnd(kind, text, i)\n    if (e >= 0) { i = e - 1; continue }\n    if ('([{'.includes(c)) depth++","    if ('([{'.includes(c)) depth++"),
"C3 a Python '#' opens a comment only at a word's start":("(kind === 'py' || !i ||",'(false || !i ||'),
'C4 no JS line comment':("kind === 'js' ? text.startsWith('//', i) :","kind === 'js' ? false :"),
'J1 no JS block comment':("if (kind === 'js' && text.startsWith('/*', i))",'if (false)'),
'J2 a JS block comment ends at its line end':("const e = text.indexOf('*/', i + 2); return e < 0 ? text.length : e + 2","const e = text.indexOf('\\n', i); return e < 0 ? text.length : e"),
'J3 no JS template literal':("if (c === '`' && kind !== 'py')","if (c === '`' && kind === 'sh')"),
'J4 a template literal ends with its line':("st.span = kind === 'js'; return 1","st.span = false; return 1"),
"J5 no JS regex literal":("  if (c === '/' && kind === 'js' && !'/*'.includes(text[i + 1])","  if (false && c === '/' && kind === 'js' && !'/*'.includes(text[i + 1])"),
"J6 a JS regex literal wherever a slash stands":("&& /(?:^|[(,=:[!&|?{};+\\-*%<>~^\\n]|\\breturn)\\s*$/.test(text.slice(Math.max(0, i - 8), i))","&& true"),
"J7 a regex class not read":("      else if (text[j] === '[') cls = true\n",""),
"J8 no template slot":("const k = st.q === '`' && kind === 'js' ? text.startsWith('${', i) && 2","const k = st.q === '`' && kind === 'js' ? false"),
"F1 no f-string slot":(": st.f ? c === '{' && 1 :",": st.f ? false :"),
"F2 an f-string's {{ opens a slot":("    if (st.f && text.startsWith('{{', i)) return 2\n",""),
"F3 a slot's line end resets the reader":(" || st.slots.some((s) => s.span)\n","\n"),
"F4 a slot's own brace closes it":("if (top && c === top.open) top.depth++","if (top && c === top.open) top.depth += 0"),
"S1 no shell backtick":("if (c === '`' && kind !== 'py')","if (c === '`' && kind === 'js')"),
"S2 a shell backtick holds its line ends":("st.span = kind === 'js'; return 1","st.span = true; return 1"),
"S3 no shell escape outside a quote":("  if (c === '\\\\' && kind === 'sh') return 2\n",""),
"S5 no shell $( slot":("st.q === '\"' && kind === 'sh' && text.startsWith('$(', i) && 2","false"),
"S6 a shell ${ is a slot":("text.startsWith('$(', i) && 2","/^\\$[({]/.test(text.slice(i, i + 2)) && 2"),
'C5 a shell # opens a comment anywhere':("(kind === 'py' || !i || /\\s/.test(text[i - 1]))",'(true)'),
}
try:
    for k, (a, b) in M.items():
        if orig.count(a) != 1:
            print(k, 'NOT APPLIED', orig.count(a))
            continue
        p.write_text(orig.replace(a, b))
        r = subprocess.run(['node', 'tools/policy/agreement.mjs', '--self-test'], capture_output=True, text=True)
        out = r.stdout + r.stderr
        fails = [l.strip() for l in out.splitlines() if l.strip().startswith('FAIL')]
        last = [l for l in out.splitlines() if 'SELF-TEST' in l]
        print(k, '|', last[-1] if last else 'no summary rc=%d' % r.returncode, '|', '; '.join(fails))
finally:
    p.write_text(orig)
