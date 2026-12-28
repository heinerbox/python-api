import matplotlib.pyplot as plt
from heinerbox import api as hb


def get_locations() -> dict[str, list[float]]:
    boxes = hb.Heinerbox.all()
    locations = [box.location for box in boxes]
    latitudes = [location.lat for location in locations]
    longitudes = [location.lon for location in locations]
    coordinates = {"lat": latitudes, "lon": longitudes}
    return coordinates

def plot_locations(locations:  dict[str, list[float]]):
    plt.scatter(locations["lon"], locations["lat"])

plot_locations(get_locations())
plt.show()
