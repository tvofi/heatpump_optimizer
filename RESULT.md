Fix done: 33e8cc9f0a232ac2bffd262eaa6930488b04bced

- **The rule:** a value is kept only where the heating start hysteresis is read and the power meter's reports have come at most 2 minutes apart for 2 minutes. Not read, all 157 rows equal main; on a meter slower than that too.
- **#5540 is in this branch** (`6e0756b6259f`) and lands with it.
- **Corrected:** the record for `622f26324e` said the limit of 2 starts more in an hour holds. It held in those 780 cells only. A meter that lags but reports often is still a known row in `BODY.md`.
- **Running:** the pins. They come as one commit on top, unless `mutation-autofix` pins first.
- **Closures:** the test machine has no `strace`, so GitHub's job decides whether a recording is missing.
