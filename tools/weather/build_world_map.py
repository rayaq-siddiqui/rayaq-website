"""Draw frontend/static/weather-map.svg from Natural Earth GeoJSON files.

Usage: python3 -I tools/weather/build_world_map.py <ne_50m_land.geojson> <ne_110m_lakes.geojson>

Natural Earth (naturalearthdata.com) is public domain. The files come from its
GitHub repository, nvkelso/natural-earth-vector. Only the standard library is needed.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
from weather_cities import project  # noqa: E402

OUTPUT = ROOT / "frontend/static/weather-map.svg"
TOLERANCE = 0.75
SMALLEST_LAND = 3
SMALLEST_LAKE = 6
ANTARCTICA_BELOW = -60


def polygon_rings(path):
    """Each polygon's outline and its holes, such as the Caspian Sea."""
    for feature in json.loads(Path(path).read_text())["features"]:
        geometry = feature["geometry"]
        polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
        for polygon in polygons:
            rings = [[(float(lon), float(lat)) for lon, lat, *_ in ring][:-1] for ring in polygon]
            yield rings[0], rings[1:]


def move_past_the_date_line(ring):
    west = min(lon for lon, _ in ring)
    east = max(lon for lon, _ in ring)
    if west < -170 and (west + east) / 2 < -169:
        return [(lon + 360, lat) for lon, lat in ring]
    return ring


def cut_at_seam(ring):
    """The ring as a line that starts and ends on the 180th meridian, or None if it isn't cut there."""
    on_seam = [abs(lon - 180) < 1e-6 for lon, _ in ring]
    for i in range(len(ring)):
        following = (i + 1) % len(ring)
        if on_seam[i] and on_seam[following]:
            line = ring[following:] + ring[:following]
            while on_seam[ring.index(line[1])]:
                line = line[1:]
            while on_seam[ring.index(line[-2])]:
                line = line[:-1]
            return line
    return None


def join_at_seam(rings):
    """Natural Earth cuts land at 180 degrees. Join the halves, so no line shows there."""
    whole, west_side, east_side = [], [], []
    for ring in rings:
        line = cut_at_seam(ring)
        if line is None:
            whole.append(ring)
        elif min(lon for lon, _ in ring) < 180 - 1e-6:
            west_side.append(line)
        else:
            east_side.append(line)
    for line in west_side:
        middle = (line[0][1] + line[-1][1]) / 2
        partner = min(east_side, key=lambda other: abs((other[0][1] + other[-1][1]) / 2 - middle), default=None)
        if partner is None or abs((partner[0][1] + partner[-1][1]) / 2 - middle) > 1:
            whole.append(line)
            continue
        east_side.remove(partner)
        whole.append(line + partner[1:-1])
    return whole + east_side


def area(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2


def simplify(points):
    """Douglas-Peucker, without recursion because some coastlines have thousands of points."""
    keep = {0, len(points) - 1}
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        (ax, ay), (bx, by) = points[first], points[last]
        length = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
        furthest, distance = None, TOLERANCE
        for i in range(first + 1, last):
            x, y = points[i]
            if length:
                gap = abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / length
            else:
                gap = ((x - ax) ** 2 + (y - ay) ** 2) ** 0.5
            if gap > distance:
                furthest, distance = i, gap
        if furthest is not None:
            keep.add(furthest)
            stack += [(first, furthest), (furthest, last)]
    return [points[i] for i in sorted(keep)]


def number(value):
    text = f"{value:.1f}".removesuffix(".0")
    return "0" if text == "-0" else text.replace("0.", ".", 1) if text.startswith(("0.", "-0.")) else text


def path_data(rings, smallest):
    parts = []
    for ring in rings:
        points = [project(max(lat, -80), lon) for lon, lat in ring]
        if area(points) < smallest:
            continue
        half = max(range(len(points)), key=lambda i: abs(points[i][0] - points[0][0]) + abs(points[i][1] - points[0][1]))
        outline = simplify(points[: half + 1]) + simplify(points[half:] + points[:1])[1:-1]
        rounded = [(round(x, 1), round(y, 1)) for x, y in outline]
        part = f"M{number(rounded[0][0])} {number(rounded[0][1])}l"
        steps = [
            (number(bx - ax), number(by - ay))
            for (ax, ay), (bx, by) in zip(rounded, rounded[1:])
            if (ax, ay) != (bx, by)
        ]
        if len(steps) < 2:
            continue
        parts.append(part + " ".join(f"{dx} {dy}" for dx, dy in steps).replace(" -", "-") + "z")
    return "".join(parts)


def grid_data():
    down = [f"M{project(0, lon)[0]:.1f}-300V900" for lon in range(-150, 181, 30)]
    across = [f"M0 {project(lat, 0)[1]:.1f}H1200" for lat in range(-40, 61, 20)]
    return "".join(down + across)


def main(land_file, lakes_file):
    polygons = list(polygon_rings(land_file))
    rings = [move_past_the_date_line(outline) for outline, _ in polygons]
    rings = [ring for ring in rings if max(lat for _, lat in ring) > ANTARCTICA_BELOW]
    land = path_data(join_at_seam(rings), SMALLEST_LAND)
    lakes = path_data(
        [hole for _, holes in polygons for hole in holes] + [outline for outline, _ in polygon_rings(lakes_file)],
        SMALLEST_LAKE,
    )
    OUTPUT.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 517">'
        "<!-- Made with Natural Earth (naturalearthdata.com), public domain. "
        "Drawn by tools/weather/build_world_map.py. -->"
        f'<path id="land" vector-effect="non-scaling-stroke" d="{land}"/>'
        f'<path id="lakes" vector-effect="non-scaling-stroke" d="{lakes}"/>'
        f'<path id="grid" vector-effect="non-scaling-stroke" d="{grid_data()}"/></svg>\n'
    )
    print(f"{OUTPUT.relative_to(ROOT)}: {OUTPUT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main(*sys.argv[1:])
