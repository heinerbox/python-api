import datetime

from heinerbox import api as hb

all_boxes = hb.Heinerbox.all() # Select all boxes
single_box = hb.Heinerbox.get(140) # Select a single box via its location ID
many_boxes = hb.Heinerbox.get_many([167, 168, 171]) # Select multiple boxes

# A single box has the location attribute
single_box.location

# Many boxes are iterable and yield single box instances
all_locations = [box.location for box in all_boxes]
for location in all_locations:
    print(f"{location.id}: {location.name}")


end = datetime.datetime.now()
start = end - datetime.timedelta(hours=1)

# Get a list of all humidity data in the timeframe
# The default limit is 100 entries
single_box.history.humidity(start=start, end=end)

# You can define higher limits, but keep the API's rate limiting in mind
single_box.history.humidity(start=start, end=end, limit=500)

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
