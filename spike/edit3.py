"""The end of a wish: taken out once due and hot, one hour at most, and a timer that wakes at its time. Run after edit.py and edit2.py."""
P = 'custom_components/heatpump_optimizer/'


def sub(f, a, b):
    s = open(P + f).read()
    assert s.count(a) == 1, (f, a, s.count(a))
    open(P + f, 'w').write(s.replace(a, b))


sub('coordinator.py', '''            await self._resolve_away()
            if self.plan_mode in SOLVING_MODES:''', '''            await self._resolve_away()
            await hot_water_by.met(self, self._dhw_temperature if self._reading_ok(CONF_DHW_TEMP_ENTITY) else None)
            if self.plan_mode in SOLVING_MODES:''')
sub('hot_water_by.py', 'async def met(coord: Any, measured: bool)', 'async def met(coord: Any, tank: float | None)')
sub('hot_water_by.py', '''    wish, tank = window(coord), (coord.data or {}).get("dhw_temperature")
    if wish is None or wish.by > dt_util.now() or not measured or tank is None:''', '''    wish = window(coord)
    if wish is None or wish.by > dt_util.now() or tank is None:''')
sub('boost.py', 'held.end.arm(first.until, now,', 'held.end.arm(first.wakes(now), now,')
sub('boost.py', 'held.book.next_end())', 'held.book.next_end(now))')
sub('wishes.py', 'def next_end(self) -> Wish | None:\n        """The wish the one timer is set for: the first to end."""',
    'def next_end(self, now: datetime) -> Wish | None:\n        """The wish the one timer is set for: the first with something to do."""')
sub('wishes.py', 'key=lambda w: w.until.timestamp()', 'key=lambda w: w.wakes(now).timestamp()')
sub('wishes.py', '''    def ended(self, now: datetime) -> bool:''', '''    def wakes(self, now: datetime) -> datetime | None:
        """Its next moment: hot water's due time, else its end."""
        if self.kind == HOT_WATER_BY and self.until is not None and utc_elapsed_seconds(due := utc_shift(self.until, -HELD), now) > 0:
            return due
        return self.until

    def ended(self, now: datetime) -> bool:''')
sub('wishes.py', 'HOT_WATER_BY = "hot_water_by"\n', '''HOT_WATER_BY = "hot_water_by"
#: How long hot water stays asked for past its due time while the tank is not there yet.
HELD = timedelta(hours=1)
''')
s = open(P + 'hot_water_by.py').read()
i, j = s.index('#: How long'), s.index('HELD, STEP')
s = s[:i] + 'STEP = timedelta(minutes=15)' + s[s.index('\n', j):]
open(P + 'hot_water_by.py', 'w').write(s.replace('HELD)', 'wishes.HELD)'))
print(open(P + 'hot_water_by.py').read())
