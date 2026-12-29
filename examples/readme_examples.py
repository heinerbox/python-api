from datetime import datetime, timedelta, UTC

from heinerbox import api as hb

all_boxes = hb.Heinerbox.all() # Select all boxes
single_box = hb.Heinerbox.get(140) # Select a single box via its location ID
many_boxes = hb.Heinerbox.get_many([167, 168, 171]) # Select multiple boxes

# Print properties for a single box
l = single_box.location
print(f"Location: {l.name}")
print(f"  Unique ID: {l.id}")
print(f"  Longitude: {l.lon}")
print(f"  Latitude:  {l.lat}")

# Many boxes are iterable and yield single box instances
all_locations = [box.location for box in all_boxes]
for location in all_locations:
    print(f"{location.id}: {location.name}")


end = datetime.now(tz=UTC)
start = end - timedelta(hours=1)

# Get a list of all humidity data in the timeframe
# The default limit is 100 entries
humidity = single_box.history.humidity(start=start, end=end)
for h in humidity:
    print(f"{h.ts.isoformat()}  {h.value:10}  {h.sensor:10}")

# You can define higher limits
humidity = single_box.history.humidity(start=start, end=end, limit=500)
for h in humidity:
    print(f"{h.ts.isoformat()}  {h.value:10}  {h.sensor:10}")

# Iterator evaluation is lazy and queries more data page by page
# The default ordering is time-descending (newest to oldest)
for reading in single_box.history.noise_level_iter(): ...

# You can specify the ordering using '+' (optional) or '-' prefixes in front of the key
# (Default is "-ts") 
for reading in single_box.history.noise_level_iter(ordering="ts"): ...

# Filter data by the name of the capturing sensor
single_box.history.air_temperature(start=start, end=end, sensor="bme280")

# Live data is accessed asynchronously
async def live_particulate_numbers():
    async for reading in single_box.live.particulate_number_concentration(): ...
