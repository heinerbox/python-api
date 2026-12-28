import asyncio

from heinerbox import api as hb


async def print_live_noise_levels():
    boxes = hb.Heinerbox.all()
    async for reading in boxes.live.noise_level():
        print(f"{reading.box_name} measured {reading.value} {reading.unit}")

asyncio.run(print_live_noise_levels())
