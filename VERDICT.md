Fix review: merge 8c77f81776c73e4e691c724f8c47dd1860629613

bus-nonce: 6dfe801c0a9ba694ac6cc1b41bb05e44
pending-ci: gate

First review. A record change: 14 files under `dev/programme/delivery/`, one line each, and nothing else.

- **The 13 rows for merged pull requests are right.** For #4779, #4782, #4851, #4883, #4884, #4886, #4889, #4890, #4891, #4893, #4894, #4895 and #4900, GitHub was asked for each: the number, the link, the merged state, the merge commit and the title all match the row.
- The 14th row is this pull request's own, marked open. Its title is the shorter one it was opened with.
- The base is main 0bd38e01, the current main. No row of another pull request is changed.

## Not run

- Any test script and the gate, by this reviewer. pending-ci: gate

## Findings

- Note: rows-left-open: after this change the rows of #4821, #4837, #4846, #4860 and #4877 still read open although main holds their merges. The next record beat owes them. Carry: dismissed: the next record beat writes them
