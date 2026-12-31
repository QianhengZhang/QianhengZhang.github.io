#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "pyshp==3.2.1",
#   "shapely==2.2.0",
#   "pyproj==3.8.0",
#   "cairosvg==2.9.0",
#   "pillow==12.1.1",
# ]
# ///
"""Rebuild the homepage Madison map from public U.S. Census geometries.

Usage (repo root): uv run scripts/render_madison.py
The source ZIPs are downloaded into ignored local/tiger2024/ on first run.
CairoSVG's Cairo shared library is required for the social-card WebP.
On macOS with Homebrew: brew install cairo; export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import cairosvg
import shapefile
from PIL import Image
from pyproj import CRS, Transformer
from shapely import make_valid
from shapely.geometry import Point, Polygon, box, shape
from shapely.ops import transform, unary_union

BASE = "https://www2.census.gov/geo/tiger/TIGER2024"
DATA = {
    "water": ("AREAWATER", "tl_2024_55025_areawater.zip"),
    "roads": ("ROADS", "tl_2024_55025_roads.zip"),
    "area_landmarks": ("AREALM", "tl_2024_55_arealm.zip"),
    "point_landmarks": ("POINTLM", "tl_2024_55_pointlm.zip"),
}
W, H = 560, 400
METRES_PER_UNIT = 20
CENTRE_LONLAT = (-89.395, 43.079)
GEO_CRS, MAP_CRS = CRS.from_epsg(4269), CRS.from_epsg(26916)
FORWARD = Transformer.from_crs(GEO_CRS, MAP_CRS, always_xy=True)
REVERSE = Transformer.from_crs(MAP_CRS, GEO_CRS, always_xy=True)
CX, CY = FORWARD.transform(*CENTRE_LONLAT)
XMIN, XMAX = CX - W * METRES_PER_UNIT / 2, CX + W * METRES_PER_UNIT / 2
YMIN, YMAX = CY - H * METRES_PER_UNIT / 2, CY + H * METRES_PER_UNIT / 2
CLIP = box(XMIN, YMIN, XMAX, YMAX)
GEO_BOUNDS = REVERSE.transform_bounds(XMIN, YMIN, XMAX, YMAX, densify_pts=21)
SIMPLIFY_METRES = 1.0  # 0.05 viewBox units; never screen-scale generalisation
ROAD_STYLE = {
    "local": ("#8b9a92", 0.5, 0.75),
    "service": ("#81938d", 0.58, 0.8),
    "secondary": ("#56766f", 0.9, 0.95),
    "primary": ("#365a55", 1.25, 1.0),
}
ROAD_CLASS = {
    "S1100": "primary", "S1200": "secondary", "S1400": "local",
    "S1630": "service", "S1640": "service",
}


def coordinate_xy(x, y):
    return ((x - XMIN) / METRES_PER_UNIT, (YMAX - y) / METRES_PER_UNIT)


def project_lonlat(lon, lat):
    return coordinate_xy(*FORWARD.transform(lon, lat))


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") or "0"


def path_points(points, close=False):
    xy = [coordinate_xy(*p[:2]) for p in points]
    if not xy:
        return ""
    # All output is true projected coordinates, rounded only to 0.2 m.
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in xy) + ("Z" if close else "")


def pieces(geom, *, polygon):
    """Extract only drawable component types after clipping or make_valid."""
    allowed = {"Polygon"} if polygon else {"LineString", "LinearRing"}
    if geom.is_empty:
        return
    if geom.geom_type in allowed:
        yield geom
    elif hasattr(geom, "geoms"):
        for part in geom.geoms:
            yield from pieces(part, polygon=polygon)


def overlaps_geographic(bbox):
    a, b, c, d = bbox
    x0,y0,x1,y1 = GEO_BOUNDS
    return a <= x1 and c >= x0 and b <= y1 and d >= y0


def source_file(cache, category):
    folder, filename = DATA[category]
    url = f"{BASE}/{folder}/{filename}"
    local = cache / filename
    if not local.exists():
        with urlopen(url, timeout=90) as res:
            raw = res.read()
        # Validate the archive before saving to cache.
        with ZipFile(io.BytesIO(raw)) as archive:
            if archive.testzip():
                raise RuntimeError(f"Corrupt download: {url}")
        local.write_bytes(raw)
    with ZipFile(local) as archive:
        prj = next(n for n in archive.namelist() if n.lower().endswith(".prj"))
        actual_crs = CRS.from_wkt(archive.read(prj).decode().strip())
        if not actual_crs.equals(GEO_CRS, ignore_axis_order=True):
            raise RuntimeError(f"Unexpected input CRS for {filename}: {actual_crs}")
    return local, {
        "url": url,
        "sha256": hashlib.sha256(local.read_bytes()).hexdigest(),
        "source_crs": "NAD83 (EPSG:4269)",
    }


def land_water(reader):
    clipped = []
    counts = Counter()
    named = {}
    for record in reader.iterShapeRecords():
        if not overlaps_geographic(record.shape.bbox):
            continue
        geom = shape(record.shape.__geo_interface__)
        if not geom.is_valid:
            geom = make_valid(geom)
        projected = transform(FORWARD.transform, geom)
        cut = projected.intersection(CLIP)
        polys = list(pieces(cut, polygon=True))
        if not polys:
            continue
        clipped.extend(polys)
        counts["features"] += 1
        name = record.record.as_dict()["FULLNAME"]
        if name in {"Mendota Lk", "Monona Lk"}:
            named[name] = unary_union(polys)
    union = unary_union(clipped).simplify(SIMPLIFY_METRES, preserve_topology=True)
    assert union.is_valid
    polylist = list(pieces(union, polygon=True))
    counts["polygon_parts"] = len(polylist)
    paths = []
    for poly in polylist:
        d = path_points(poly.exterior.coords, close=True)
        d += "".join(path_points(r.coords, close=True) for r in poly.interiors)
        paths.append(f'<path d="{d}"/>')
    return "\n".join(paths), union, dict(counts), named


def roads(reader):
    lines = {key: [] for key in ROAD_STYLE}
    counts = Counter()
    source_ids = set()
    for record in reader.iterShapeRecords():
        attrs = record.record.as_dict()
        road_class = ROAD_CLASS.get(attrs["MTFCC"])
        if road_class is None or not overlaps_geographic(record.shape.bbox):
            continue
        line = shape(record.shape.__geo_interface__)
        cut = transform(FORWARD.transform, line).intersection(CLIP)
        cut = cut.simplify(SIMPLIFY_METRES, preserve_topology=True)
        parts = list(pieces(cut, polygon=False))
        if not parts:
            continue
        counts[road_class] += 1
        source_ids.add(attrs["LINEARID"])
        lines[road_class].extend(path_points(p.coords) for p in parts)
    groups = []
    # Minor roads first; more important routes above them.
    for category, (colour, width, opacity) in ROAD_STYLE.items():
        d = "".join(lines[category])
        if d:
            groups.append(f'<path data-road-class="{category}" d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "\n".join(groups), dict(counts), len(source_ids)


def landmark(reader, *, name, kind):
    matches = []
    for rec in reader.iterShapeRecords():
        a = rec.record.as_dict()
        if a["FULLNAME"] != name:
            continue
        if kind == "point":
            lon, lat = rec.shape.points[0]
            ident = a["POINTID"]
        else:
            lon, lat = float(a["INTPTLON"]), float(a["INTPTLAT"])
            ident = a["AREAID"]
        matches.append({"source_name": name, "source_id": ident, "lon": lon, "lat": lat})
    if len(matches) != 1:
        raise RuntimeError(f"Landmark expected once: {name}, got {len(matches)}")
    result = matches[0]
    x, y = project_lonlat(result["lon"], result["lat"])
    if not (0 < x < W and 0 < y < H):
        raise RuntimeError(f"Landmark not in map bounds: {name}")
    result["viewbox_xy"] = [x, y]
    return result


def build_svg(water_paths, road_paths, campus, capitol, named_lakes, water):
    ux, uy = campus["viewbox_xy"]
    kx, ky = capitol["viewbox_xy"]
    # Label anchors are hand selected *within actual named water geometry*.
    lake1 = (-89.422, 43.095)
    lake2 = (-89.3583398, 43.0684018)  # Monona Lk TIGER interior point
    for key, lonlat in (("Mendota Lk", lake1), ("Monona Lk", lake2)):
        if not named_lakes[key].covers(Point(FORWARD.transform(*lonlat))):
            raise RuntimeError(f"Label would be outside actual lake: {key}")
    for mark in (campus, capitol):
        if water.covers(Point(FORWARD.transform(mark["lon"], mark["lat"]))):
            raise RuntimeError(f"Landmark falls on water: {mark['source_name']}")
    lx, ly = project_lonlat(*lake1)
    mx, my = project_lonlat(*lake2)
    # Also verify a conservative complete Monona text footprint, including
    # its rotation and mobile text expansion, fits inside the mapped lake.
    theta = math.radians(-21)
    corners = []
    for dx, dy in [(-84, -24), (84, -24), (84, 5), (-84, 5)]:
        px = mx + dx * math.cos(theta) - dy * math.sin(theta)
        py = my + dx * math.sin(theta) + dy * math.cos(theta)
        corners.append((XMIN + px * METRES_PER_UNIT, YMAX - py * METRES_PER_UNIT))
    assert named_lakes["Monona Lk"].covers(Polygon(corners))
    # True North, not an arbitrary angle; UTM grid convergence at map centre.
    northx, northy = FORWARD.transform(CENTRE_LONLAT[0], CENTRE_LONLAT[1] + .01)
    true_north_deg = math.degrees(math.atan2(northx - CX, northy - CY))
    # The 100-unit scale is exactly 2,000 projected metres in this viewBox.
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Madison, Wisconsin: actual road network and lake shorelines from 2024 Census TIGER/Line, with the UW campus at Bascom Hall west of Wisconsin State Capitol.">
<title>Madison, Wisconsin</title>
<desc>Vector geometry from Census TIGER/Line 2024; NAD83 / UTM zone 16N (EPSG:26916). University marker at Bascom Hall, Capitol at the Census area landmark interior point.</desc>
<rect width="{W}" height="{H}" fill="#f2eddf"/>
<g fill="#7db5bf" stroke="#658c91" stroke-width="0.48" fill-rule="evenodd">
{water_paths}
</g>
<g aria-hidden="true">
{road_paths}
</g>
<g class="lake-label" fill="#174752" font-size="19" letter-spacing="1.7" font-family="Georgia,serif" font-style="italic" text-anchor="middle">
<text x="{num(lx)}" y="{num(ly)}">Lake Mendota</text>
<text x="{num(mx)}" y="{num(my)}" transform="rotate(-21 {num(mx)} {num(my)})">Lake Monona</text>
</g>
<g fill="#173e3b" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="15" class="map-labels">
<path fill="#fffdf5" stroke="#345550" d="M12 12h183v33H12z"/>
<text x="103.5" y="35" text-anchor="middle">MADISON · WI</text>
<g transform="translate({num(ux)} {num(uy)})">
<title>UW–Madison (Bascom Hall)</title>
<circle r="9.5" fill="#bc391a" stroke="white" stroke-width="2.8"/>
<path class="campus-line" stroke="#552c1f" fill="none" stroke-width="1.2" d="M0 -10V-48h54"/>
<rect x="17" y="-76" width="155" height="35" fill="#173e3b"/>
<text x="27" y="-52" fill="white">UW–Madison</text>
</g>
<g transform="translate({num(kx)} {num(ky)})">
<title>Wisconsin State Capitol</title>
<circle r="5.5" stroke="white" stroke-width="2.2"/>
<path class="capitol-line" d="M0 6v30h-20" stroke="#173e3b" fill="none" stroke-width="1.2"/>
<rect x="-203" y="22" width="188" height="34" fill="#fffdf5"/>
<text x="-191" y="46">State Capitol</text>
</g>
<g transform="translate(16 353)">
<rect width="133" height="42" fill="#fffdf5"/>
<path d="M10 30h100v3H10z"/>
<text x="9" y="23">0</text><text x="69" y="23">2 km</text>
</g>
<g transform="translate(524 34)">
<circle r="23" fill="#fffdf5"/>
<text x="0" y="-4" text-anchor="middle">N</text>
<path d="M0 -2L7 15 0 11 -7 15Z" transform="rotate({num(true_north_deg)})"/>
</g>
</g>
</svg>"""
    return svg, [lx, ly], [mx, my], true_north_deg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parents[1]
    parser.add_argument("--cache", type=Path, default=root / "local" / "tiger2024")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    sources = {}
    readers = {}
    for key in DATA:
        f, sources[key] = source_file(args.cache, key)
        readers[key] = shapefile.Reader(str(f))
    water_paths, water_geom, water_counts, named_lakes = land_water(readers["water"])
    road_paths, road_counts, road_ids = roads(readers["roads"])
    campus = landmark(readers["point_landmarks"], name="University of Wisconsin-Bascom Hall", kind="point")
    capitol = landmark(readers["area_landmarks"], name="Wisconsin State Capitol", kind="area")
    svg, mendota_label, monona_label, north_deg = build_svg(water_paths, road_paths, campus, capitol, named_lakes, water_geom)
    intro = "<!-- Generated by scripts/render_madison.py from public TIGER/Line data; do not edit map geometry by hand. -->\n"
    include = intro + '<figure class="plate">\n<div class="map-stage">\n' + svg + '\n</div>\n<figcaption class="map-source"><a href="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2024.html">TIGER/Line 2024</a></figcaption>\n</figure>\n'
    (root / "_includes" / "madison.html").write_text(include, encoding="utf-8")
    # The homepage itself embeds the SVG directly. The WebP serves Open Graph.
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=W*3, output_height=H*3)
    image = Image.open(io.BytesIO(png)).convert("RGB")
    image.save(root / "images" / "atlas" / "madison.webp", "WEBP", lossless=True, method=6)
    manifest = {
        "description": "Homepage Madison basemap; all geometry and landmark coordinates are Census TIGER/Line 2024, not AI-generated.",
        "source_urls": sources,
        "viewbox": [0, 0, W, H],
        "projection": "NAD83 / UTM zone 16N (EPSG:26916)",
        "projected_bounds_m": [XMIN, YMIN, XMAX, YMAX],
        "geographic_center_lonlat": list(CENTRE_LONLAT),
        "metres_per_svg_unit": METRES_PER_UNIT,
        "simplification_metres": SIMPLIFY_METRES,
        "scale_bar_projected_metres": 2000,
        "true_north_rotation_degrees": north_deg,
        "water": water_counts,
        "roads_by_class": road_counts,
        "distinct_road_ids": road_ids,
        "landmarks": {"campus": campus, "capitol": capitol},
        "lake_label_xy": {"Lake Mendota": mendota_label, "Lake Monona": monona_label},
    }
    (root / "scripts" / "madison-map-provenance.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
