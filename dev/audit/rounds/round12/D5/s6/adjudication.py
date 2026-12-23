"""Units whose literal probe fails while a competent reading of the text holds: the seat's ruling and its ground, per unit."""
_C, _P, _H, _R, _S, _L, _V = ("tools/audit/carry_audit.py#", "tools/audit/seat/plan_page.py#", "tools/audit/seat/plan_phases.py#",
                          "tools/audit/seat/roster_lib.py#", "tools/ci/shards.py#", "tools/merge/ledger_merge.py#",
                              "tools/audit/check_scopes.py#")
_FENCE = "the probe is an unclosed fence, which no text calls a fence"
_UTF8 = "the probe is a file of non-UTF-8 bytes; every failure the text lists is handled"
DISMISSED = {
    _C + "6a68c8b887": _FENCE, _C + "f117f0d6fa": _FENCE,
    _C + "b6a9803e9d": "the count is of the round's live roster, which leads the tree's copy",
    _C + "cda85bc369": "the harness reports the killed rows when run, not in its text",
    _C + "fe4f190d38": "handed on means led or carrying a marker, and those are findings",
    _C + "6b8e2d90b7": "a heading that abbreviates the rule its own docstring states whole",
    _C + "7e32402058": "each pin sits beside a negative case, unlabelled",
    _C + "64db8d7844": "the text speaks of the section; the probe's item is led by its own first word",
    _P + "886805dda7": "the reason is printed on the page, under another label",
    _P + "259ab3ef31": "every svg the page emits has a viewBox",
    _P + "c3f9788329": "true of an unsegmented bar, the only one the line above draws a label in",
    _P + "fd34be0706": "a narrow band carries its reason as the hover title",
    _H + "57f58cfaa0": "each refusal the function drives is driven against its own fixture",
    _S + "26706aed53": "the literal is a key of the recorded duration table, not a job listing",
    _L + "0ac08a3d38": "the probe is a number at the file's root, where the register holds none",
    _L + "a3741c876f": "no ledger in the tree holds an escaped character beside which one is pasted",
    _L + "0516270cb3": "true of the fixture it heads; the committed register is finding D5-s6-01",
    _V + "7135dd3802": "the probe puts a digit between the words; the text's cases are punctuation and space",
    _V + "2450784638": "the probe is an unlisted interpreter wrapper ahead of the script",
    _V + "9b00a7fa48": "the probe is a method call; the callers the text describes are plain functions",
    _R + "3cd58e71c5": "every reader is every tool that raises through it; two that print an unread line exit by design",
    _R + "a7ecafdb82": _UTF8, _R + "30d2778253": _UTF8, _R + "6b712a38d5": _UTF8, _R + "200930cd7c": _UTF8,
}
