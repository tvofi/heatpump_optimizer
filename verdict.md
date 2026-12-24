Fix review: blocked 77275af45a0152e835c1b31664b383d3d781789c record-content: one added entry does not belong in the repository

bus-nonce: 2f18ca6adfb20a93967b5fc23c62b346
pending-ci: gate

First review of `dev/programme/RULINGS.md` and the pull request's own row.

## The block

- One of the entries added for 2026-12-23 is outside what `CLAUDE.md` lets the repository carry. It was named to the dispatching seat directly and is not described here. The repair is to delete that entry whole. No other line needs to change for it. Carry: dismissed: named to the dispatching seat directly

## What holds

- Every other addition is about how the work is run: the mandate, the instrument freeze, the cap on open pull requests, review and merge steps, standing seats. None states an opinion on anything else.
- The mandate bullet matches comment 7995383668 on #3394 word for word, scope and both times included. The two older mandates are in the closing list.
- Each new entry is dated. Those without the owner's own words are marked "as recorded".
- No existing entry is lost but the old mandate bullet, which the new one replaces. One existing entry of 2026-11-13 gains the words "Narrowed by the next two entries".

## Notes

- Note: quote-dropped: the replaced mandate bullet also held the owner's words of 2026-11-15 that extended mandate 6893738184. The closing list could keep them. Carry: dismissed: optional, git history keeps them
- Note: quotes-unconfirmed: three quotes of 2026-12-23 (the 42 open pull requests, groups never on hold, #4780) could not be compared with a source by this reviewer. Carry: dismissed: the recording seat holds the source

## Not run

- Any test script and the gate. pending-ci: gate
