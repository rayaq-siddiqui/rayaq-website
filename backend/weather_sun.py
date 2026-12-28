import math

from weather_cities import project

DAY = 86400
# The sun's upper edge touches the horizon a little early because air bends its light.
_HORIZON = math.radians(-0.833)


def _position(timestamp):
    """The sun's declination in radians, and the longitude in degrees where it is noon."""
    days = timestamp / DAY - 10957.5
    mean_longitude = math.radians(280.460 + 0.9856474 * days)
    anomaly = math.radians(357.528 + 0.9856003 * days)
    longitude = mean_longitude + math.radians(1.915 * math.sin(anomaly) + 0.020 * math.sin(2 * anomaly))
    tilt = math.radians(23.439 - 0.0000004 * days)
    declination = math.asin(math.sin(tilt) * math.sin(longitude))
    right_ascension = math.atan2(math.cos(tilt) * math.sin(longitude), math.cos(longitude))
    equation = math.remainder(mean_longitude - right_ascension, 2 * math.pi)
    noon_longitude = 180 - (timestamp % DAY) / DAY * 360 - math.degrees(equation)
    return declination, noon_longitude


def height(latitude, longitude, timestamp):
    """The sine of the sun's angle above the horizon: 1 overhead, 0 at the horizon, negative at night."""
    declination, noon_longitude = _position(timestamp)
    lat = math.radians(latitude)
    hour_angle = math.radians(longitude - noon_longitude)
    return math.sin(lat) * math.sin(declination) + math.cos(lat) * math.cos(declination) * math.cos(hour_angle)


def is_up(latitude, longitude, timestamp):
    return height(latitude, longitude, timestamp) > math.sin(_HORIZON)


def rise_and_set(latitude, longitude, midday):
    """Sunrise and sunset around a local midday timestamp, or "up"/"down" when there is neither."""
    noon = midday
    for _ in range(2):
        declination, noon_longitude = _position(noon)
        noon += math.remainder(noon_longitude - longitude, 360) / 360 * DAY
    declination, _ = _position(noon)
    lat = math.radians(latitude)
    cosine = (math.sin(_HORIZON) - math.sin(lat) * math.sin(declination)) / (
        math.cos(lat) * math.cos(declination)
    )
    if cosine < -1:
        return "up"
    if cosine > 1:
        return "down"
    half_day = math.acos(cosine) / (2 * math.pi) * DAY
    return round(noon - half_day), round(noon + half_day)


def night_path(timestamp):
    """The dark half of the map as an SVG path, drawn past the edges so zooming never shows its end."""
    declination, noon_longitude = _position(timestamp)
    if abs(declination) < 0.002:
        declination = 0.002
    edge = []
    for longitude in range(-206, 227, 6):
        hour_angle = math.radians(longitude - noon_longitude)
        latitude = math.degrees(math.atan(-math.cos(hour_angle) / math.tan(declination)))
        x, y = project(max(-85, min(85, latitude)), longitude)
        edge.append(f"{x:.0f} {y:.0f}")
    dark_pole = 1100 if declination > 0 else -400
    return f"M-120 {dark_pole}L{'L'.join(edge)}L1320 {dark_pole}z"
