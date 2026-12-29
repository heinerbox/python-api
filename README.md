# Heinerbox Python API

The [Heinerbox](https://heinerbox.tu-darmstadt.de) is an an environmental sensor box, which has been developed in the [emergenCITY](https://www.emergencity.de) research center at the [Technical University of Darmstadt](https://www.tu-darmstadt.de/), Germany.
Currently, about 40 boxes are deployed on lamp posts in the Martinsviertel area of Darmstadt, measuring microclimate, particulate matter, noise levels, noise classes and vehicle counts.
This Python library is designed to give easy access to the collected data using the [Heinerbox open data API](https://api.heinerbox.tu-darmstadt.de).
It can be used to access historic and live data with all related metadata.

While this library is released under a permissive [MIT license](LICENSE), using the data has to happen in accordance with the rules presented in the [specification file](https://api.heinerbox.tu-darmstadt.de/api/v1/openapi.json).
This specifically means that, while AI agents can implement code importing this library, the AI agent must never execute requests against the API by itself.

## Installation

To install, run:

```bash
pip install heinerbox-api
```

If you want to run the examples, install the `examples` extras:

```bash
pip install 'heinerbox-api[examples]'
```

## Usage

For easy access to the data, use the `Heinerbox` class:

```py
from heinerbox import api as hb

all_boxes = hb.Heinerbox.all() # Select all boxes
single_box = hb.Heinerbox.get(140) # Select a single box via its location ID
many_boxes = hb.Heinerbox.get_many([167, 168, 171]) # Select multiple boxes
```

A single `Heinerbox` carries various attributes.
A selection of `Heinerboxes` is iterable and yields `Heinerbox` instances

### Location Information

Each box selection carries its `location` information.
A location is a place where a sensor box can be mounted, and has a unique identifier (`location.id`).
When a sensor box fails and needs to be replaced, the location stays the same, but the ID of the box at the location changes.
This is to keep track of changed hardware, e.g., replacing sensors with an already long lifetime with fresh ones, which may introduce biases.

```py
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
```

### Historic Data

Historic data can be accessed as full lists or as iterators.
Any of the following examples work with singular boxes (`single_box`) or a larger selection (`many_boxes` or `all_boxes`).

List access is capped at 100 entries by default, but can be overwritten using the `limit` parameter.
However, choose this wisely so you do not run into the API's rate limit.

```py
from datetime import datetime, timedelta, UTC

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
```

Iteration happens lazily via paginated queries.
The default ordering is time-descending (newest to oldest).

```py
# Lazy pagination here
for reading in single_box.history.noise_level_iter(): ...

# You can specify the ordering using '+' (optional) or '-' prefixes in front of the key
# (Default is "-ts") 
for reading in single_box.history.noise_level_iter(ordering="ts"): ...
```

You can also specify a filter for sensor names.
For instance, air temperature and humidity are captured by various sensors:

```py
# Filter data by the name of the capturing sensor
single_box.history.air_temperature(start=start, end=end, sensor="bme280")
```

### Live Data

Access for live data happens asynchronously.

```py
async def live_particulate_numbers():
    async for reading in single_box.live.particulate_number_concentration(): ...
```

It is usable with the `sensor` filter.

### More Examples

The `examples` directory contains more examples, like how you can use the data to plot a map of sensor box locations with matplotlib.
