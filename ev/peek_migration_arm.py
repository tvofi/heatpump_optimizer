def _migrating_peek_arm(by_name) -> None:
    """A peek that migrates a document saves from inside its own read, with the owner's load parked on it (#1869, #4496)."""
    key, healthy = by_name["ledger"]
    real, parked = _BaseStore.async_load, []
    _storage._DISK[key], _storage._VERSIONS[key] = json.dumps(healthy), 1

    async def _shared(self):
        if parked:
            return await parked[0]
        parked.append(asyncio.get_running_loop().create_future())
        await asyncio.sleep(0)  # the owner's load starts here
        parked[0].set_result(data := await real(self))
        return data

    async def _both():
        store = _store.LedgerStore(FakeHass(), 2, key)
        tasks = [asyncio.create_task(read()) for read in (store.async_peek, store.async_load)]
        return len((await asyncio.wait(tasks, timeout=2))[0])

    _BaseStore.async_load = _shared
    try:
        landed = asyncio.run(_both())
    finally:
        _BaseStore.async_load = real
        _storage._DISK.clear()
        _storage._VERSIONS.pop(key, None)
    R.check("a peek that migrates its document lands with the owner's load parked on it (#1869, #4496)",
            landed == 2, f"reads landed: {landed} of 2")
