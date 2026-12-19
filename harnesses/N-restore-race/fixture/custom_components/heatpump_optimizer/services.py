async def handle_set_mode(call, coord):
    await coord.async_set_mode(call.data["mode"])
