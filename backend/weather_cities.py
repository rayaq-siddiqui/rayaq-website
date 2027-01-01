import math
import re
import unicodedata

# (name, place, latitude, longitude, time zone), then any other names people search for.
_CITIES_BY_REGION = {
    "North America": [
        ("Boston", "Massachusetts, US", 42.3601, -71.0589, "America/New_York"),
        ("Calgary", "Alberta, Canada", 51.0447, -114.0719, "America/Edmonton"),
        ("Cambridge", "Ontario, Canada", 43.3616, -80.3144, "America/Toronto"),
        ("Chicago", "Illinois, US", 41.8781, -87.6298, "America/Chicago"),
        ("Denver", "Colorado, US", 39.7392, -104.9903, "America/Denver"),
        ("Houston", "Texas, US", 29.7604, -95.3698, "America/Chicago"),
        ("Los Angeles", "California, US", 34.0522, -118.2437, "America/Los_Angeles", "la"),
        ("Miami", "Florida, US", 25.7617, -80.1918, "America/New_York"),
        ("Montreal", "Quebec, Canada", 45.5019, -73.5674, "America/Toronto"),
        ("New York", "New York, US", 40.7128, -74.0060, "America/New_York", "nyc"),
        ("Ottawa", "Ontario, Canada", 45.4215, -75.6972, "America/Toronto"),
        ("San Francisco", "California, US", 37.7749, -122.4194, "America/Los_Angeles", "sf"),
        ("San Jose", "California, US", 37.3382, -121.8863, "America/Los_Angeles"),
        ("Seattle", "Washington, US", 47.6062, -122.3321, "America/Los_Angeles"),
        ("Toronto", "Ontario, Canada", 43.6532, -79.3832, "America/Toronto"),
        ("Vancouver", "British Columbia, Canada", 49.2827, -123.1207, "America/Vancouver"),
        ("Washington", "DC, US", 38.9072, -77.0369, "America/New_York"),
    ],
    "Latin America": [
        ("Bogotá", "Colombia", 4.7110, -74.0721, "America/Bogota"),
        ("Buenos Aires", "Argentina", -34.6037, -58.3816, "America/Argentina/Buenos_Aires"),
        ("Caracas", "Venezuela", 10.4806, -66.9036, "America/Caracas"),
        ("Havana", "Cuba", 23.1136, -82.3666, "America/Havana"),
        ("Lima", "Peru", -12.0464, -77.0428, "America/Lima"),
        ("Mexico City", "Mexico", 19.4326, -99.1332, "America/Mexico_City"),
        ("Montevideo", "Uruguay", -34.9011, -56.1645, "America/Montevideo"),
        ("Panama City", "Panama", 8.9824, -79.5199, "America/Panama"),
        ("Quito", "Ecuador", -0.1807, -78.4678, "America/Guayaquil"),
        ("Rio de Janeiro", "Brazil", -22.9068, -43.1729, "America/Sao_Paulo"),
        ("Santiago", "Chile", -33.4489, -70.6693, "America/Santiago"),
        ("São Paulo", "Brazil", -23.5505, -46.6333, "America/Sao_Paulo"),
    ],
    "Europe and Türkiye": [
        ("Amsterdam", "Netherlands", 52.3676, 4.9041, "Europe/Amsterdam"),
        ("Ankara", "Türkiye", 39.9334, 32.8597, "Europe/Istanbul", "turkey"),
        ("Athens", "Greece", 37.9838, 23.7275, "Europe/Athens"),
        ("Barcelona", "Spain", 41.3874, 2.1686, "Europe/Madrid"),
        ("Berlin", "Germany", 52.5200, 13.4050, "Europe/Berlin"),
        ("Brussels", "Belgium", 50.8503, 4.3517, "Europe/Brussels"),
        ("Budapest", "Hungary", 47.4979, 19.0402, "Europe/Budapest"),
        ("Copenhagen", "Denmark", 55.6761, 12.5683, "Europe/Copenhagen"),
        ("Dublin", "Ireland", 53.3498, -6.2603, "Europe/Dublin"),
        ("Helsinki", "Finland", 60.1699, 24.9384, "Europe/Helsinki"),
        ("Istanbul", "Türkiye", 41.0082, 28.9784, "Europe/Istanbul", "turkey"),
        # Kyiv's own zone was renamed in 2022, so systems differ on its name. Helsinki keeps the same time.
        ("Kyiv", "Ukraine", 50.4501, 30.5234, "Europe/Helsinki", "kiev"),
        ("Lisbon", "Portugal", 38.7223, -9.1393, "Europe/Lisbon"),
        ("London", "United Kingdom", 51.5074, -0.1278, "Europe/London", "uk england"),
        ("Madrid", "Spain", 40.4168, -3.7038, "Europe/Madrid"),
        ("Moscow", "Russia", 55.7558, 37.6173, "Europe/Moscow"),
        ("Oslo", "Norway", 59.9139, 10.7522, "Europe/Oslo"),
        ("Paris", "France", 48.8566, 2.3522, "Europe/Paris"),
        ("Prague", "Czechia", 50.0755, 14.4378, "Europe/Prague"),
        ("Reykjavik", "Iceland", 64.1466, -21.9426, "Atlantic/Reykjavik"),
        ("Rome", "Italy", 41.9028, 12.4964, "Europe/Rome"),
        ("Stockholm", "Sweden", 59.3293, 18.0686, "Europe/Stockholm"),
        ("Trabzon", "Türkiye", 41.0027, 39.7168, "Europe/Istanbul", "turkey"),
        ("Vienna", "Austria", 48.2082, 16.3738, "Europe/Vienna"),
        ("Warsaw", "Poland", 52.2297, 21.0122, "Europe/Warsaw"),
        ("Zurich", "Switzerland", 47.3769, 8.5417, "Europe/Zurich"),
    ],
    "Africa and the Middle East": [
        ("Accra", "Ghana", 5.6037, -0.1870, "Africa/Accra"),
        ("Addis Ababa", "Ethiopia", 9.0300, 38.7400, "Africa/Addis_Ababa"),
        ("Amman", "Jordan", 31.9539, 35.9106, "Asia/Amman"),
        ("Baghdad", "Iraq", 33.3152, 44.3661, "Asia/Baghdad"),
        ("Cairo", "Egypt", 30.0444, 31.2357, "Africa/Cairo"),
        ("Cape Town", "South Africa", -33.9249, 18.4241, "Africa/Johannesburg"),
        ("Casablanca", "Morocco", 33.5731, -7.5898, "Africa/Casablanca"),
        ("Dakar", "Senegal", 14.7167, -17.4677, "Africa/Dakar"),
        ("Doha", "Qatar", 25.2854, 51.5310, "Asia/Qatar"),
        ("Dubai", "United Arab Emirates", 25.2048, 55.2708, "Asia/Dubai", "uae"),
        ("Johannesburg", "South Africa", -26.2041, 28.0473, "Africa/Johannesburg"),
        ("Kinshasa", "DR Congo", -4.4419, 15.2663, "Africa/Kinshasa"),
        ("Lagos", "Nigeria", 6.5244, 3.3792, "Africa/Lagos"),
        ("Mecca", "Saudi Arabia", 21.3891, 39.8579, "Asia/Riyadh", "makkah"),
        ("Nairobi", "Kenya", -1.2921, 36.8219, "Africa/Nairobi"),
        ("Riyadh", "Saudi Arabia", 24.7136, 46.6753, "Asia/Riyadh"),
        ("Tehran", "Iran", 35.6892, 51.3890, "Asia/Tehran"),
    ],
    "Asia": [
        ("Bangkok", "Thailand", 13.7563, 100.5018, "Asia/Bangkok"),
        ("Beijing", "China", 39.9042, 116.4074, "Asia/Shanghai"),
        ("Bengaluru", "India", 12.9716, 77.5946, "Asia/Kolkata", "bangalore"),
        ("Colombo", "Sri Lanka", 6.9271, 79.8612, "Asia/Colombo"),
        ("Delhi", "India", 28.6139, 77.2090, "Asia/Kolkata"),
        ("Dhaka", "Bangladesh", 23.8103, 90.4125, "Asia/Dhaka"),
        ("Ho Chi Minh City", "Vietnam", 10.8231, 106.6297, "Asia/Ho_Chi_Minh", "saigon"),
        ("Hong Kong", "Hong Kong SAR", 22.3193, 114.1694, "Asia/Hong_Kong"),
        ("Islamabad", "Pakistan", 33.6844, 73.0479, "Asia/Karachi"),
        ("Jakarta", "Indonesia", -6.2088, 106.8456, "Asia/Jakarta"),
        ("Karachi", "Pakistan", 24.8607, 67.0011, "Asia/Karachi"),
        ("Kathmandu", "Nepal", 27.7172, 85.3240, "Asia/Kathmandu"),
        ("Kolkata", "India", 22.5726, 88.3639, "Asia/Kolkata", "calcutta"),
        ("Kuala Lumpur", "Malaysia", 3.1390, 101.6869, "Asia/Kuala_Lumpur"),
        ("Lahore", "Pakistan", 31.5204, 74.3587, "Asia/Karachi"),
        ("Manila", "Philippines", 14.5995, 120.9842, "Asia/Manila"),
        ("Mumbai", "India", 19.0760, 72.8777, "Asia/Kolkata", "bombay"),
        ("Osaka", "Japan", 34.6937, 135.5023, "Asia/Tokyo"),
        ("Seoul", "South Korea", 37.5665, 126.9780, "Asia/Seoul"),
        ("Shanghai", "China", 31.2304, 121.4737, "Asia/Shanghai"),
        ("Singapore", "Singapore", 1.3521, 103.8198, "Asia/Singapore"),
        ("Taipei", "Taiwan", 25.0330, 121.5654, "Asia/Taipei"),
        ("Tashkent", "Uzbekistan", 41.2995, 69.2401, "Asia/Tashkent"),
        ("Tokyo", "Japan", 35.6762, 139.6503, "Asia/Tokyo"),
    ],
    "Oceania": [
        ("Auckland", "New Zealand", -36.8509, 174.7645, "Pacific/Auckland"),
        ("Melbourne", "Australia", -37.8136, 144.9631, "Australia/Melbourne"),
        ("Perth", "Australia", -31.9523, 115.8613, "Australia/Perth"),
        ("Sydney", "Australia", -33.8688, 151.2093, "Australia/Sydney"),
    ],
}

_SHORT_REGION_NAMES = {
    "North America": "N America",
    "Europe and Türkiye": "Europe",
    "Africa and the Middle East": "Africa + Middle East",
}

MAP_WIDTH = 1200
MAP_HEIGHT = 517
_MAP_WEST = -170
_MAP_NORTH = 74
_REGION_PADDING = 34


def _miller(latitude):
    return 1.25 * math.log(math.tan(math.pi / 4 + 0.4 * math.radians(latitude)))


def project(latitude, longitude):
    """Miller projection. Longitudes run from -170 to 190, which keeps Russia in one piece."""
    x = (longitude - _MAP_WEST) / 360 * MAP_WIDTH
    y = (_miller(_MAP_NORTH) - _miller(latitude)) * MAP_WIDTH / (2 * math.pi)
    return x, y


def without_accents(text):
    decomposed = unicodedata.normalize("NFKD", text.lower().replace("ı", "i"))
    return "".join(letter for letter in decomposed if not unicodedata.combining(letter))


def plain(text):
    """Lowercase words without accents, for slugs and for matching what people type."""
    return re.sub(r"[\W_]+", " ", without_accents(text)).strip()


def _build_cities():
    cities = []
    for region, rows in _CITIES_BY_REGION.items():
        for name, place, latitude, longitude, timezone, *aliases in rows:
            slug = plain(name).replace(" ", "-")
            x, y = project(latitude, longitude)
            cities.append(
                {
                    "slug": slug,
                    "path": f"/weather/{slug}",
                    "name": name,
                    "place": place,
                    "region": region,
                    "lat": latitude,
                    "lon": longitude,
                    "timezone": timezone,
                    "x": round(x, 1),
                    "y": round(y, 1),
                    "search": plain(" ".join([name, place, *aliases])),
                }
            )
    return cities


CITIES = _build_cities()
BY_SLUG = {city["slug"]: city for city in CITIES}


def _build_regions():
    regions = []
    for name in _CITIES_BY_REGION:
        cities = [city for city in CITIES if city["region"] == name]
        left, right = min(c["x"] for c in cities), max(c["x"] for c in cities)
        top, bottom = min(c["y"] for c in cities), max(c["y"] for c in cities)
        box = [
            round(left - _REGION_PADDING),
            round(top - _REGION_PADDING),
            round(right - left + 2 * _REGION_PADDING),
            round(bottom - top + 2 * _REGION_PADDING),
        ]
        regions.append({"name": name, "short": _SHORT_REGION_NAMES.get(name, name), "cities": cities, "box": box})
    return regions


REGIONS = _build_regions()


def matching(query):
    """Slugs of the cities where every typed word starts some word. weather.js filters the same way."""
    terms = plain(query).split()
    return {
        city["slug"]
        for city in CITIES
        if all(any(word.startswith(term) for word in city["search"].split()) for term in terms)
    }


def _distance(a, b):
    lat_a, lat_b = math.radians(a["lat"]), math.radians(b["lat"])
    half_lat = math.sin((lat_b - lat_a) / 2) ** 2
    half_lon = math.sin(math.radians(b["lon"] - a["lon"]) / 2) ** 2
    return half_lat + math.cos(lat_a) * math.cos(lat_b) * half_lon


def nearest(city, count=4):
    others = [other for other in CITIES if other is not city]
    return sorted(others, key=lambda other: _distance(city, other))[:count]
