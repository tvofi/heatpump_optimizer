Fix done: d162a52a6ae45f8774d5795d4018bd75d8fc53a0

- **The rule:** a value is kept only where the heating start hysteresis is read and the power meter's reports have come at most 2 minutes apart for 2 minutes. Not read, all 157 rows equal main; on a meter slower than that too.
- **#5540 is in this branch** (`6e0756b6259f`) and lands with it.
- **Corrected:** the record for `622f26324e` said the limit of 2 starts more in an hour holds. It held in those 780 cells only. A meter that lags but reports often is still a known row in `BODY.md`.
- **Pins:** in the head commit. 38 sites killed, 1 equivalent, 0 unpinned.
- **Closures:** GitHub's recordings at `b6a4f5f041` are merged in.
