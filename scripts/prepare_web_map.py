"""Convert the capstone's Folium HTML export into the data and page in docs/map."""

import argparse
import hashlib
import html
import json
import mmap
from pathlib import Path
import re


DESTINATION = Path(__file__).resolve().parents[1] / "docs" / "map"
ADD_DATA = re.compile(rb'(geo_json_[a-f0-9]+)_add\((\{"features": [^\n]+\})\);')
RECOMMENDATIONS = (
    "Recommended_Crops_Historical_html",
    "Recommended_Crops_Mid_Century_Medium_Carbon_html",
    "Recommended_Crops_Mid_Century_High_Carbon_html",
)


def table_rows(markup):
    """Read the three text cells of each original Pandas recommendation row."""
    body = re.search(r"<tbody>(.*?)</tbody>", markup, re.DOTALL)
    if body is None:
        raise ValueError("Missing recommendation table")
    for row in re.findall(r"<tr>(.*?)</tr>", body[1], re.DOTALL):
        cells = re.findall(r"<td\b[^>]*>([^<]*)</td>", row)
        if len(cells) != 3:
            raise ValueError("Unexpected recommendation row")
        yield tuple(html.unescape(cell) for cell in cells)


def split_collections(source):
    map_name = re.search(rb"var (map_\w+) = L\.map\(", source)[1].decode()
    datasets = {}
    names = {}
    parts = []
    start = 0
    for match in ADD_DATA.finditer(source):
        raw = match[2]
        digest = hashlib.sha256(raw).digest()
        if digest not in names:
            collection = json.loads(raw)
            first = collection["features"][0]
            if first["geometry"]["type"] in ("Polygon", "MultiPolygon"):
                name = "boundaries"
            elif RECOMMENDATIONS[0] in first["properties"]:
                name = "fields"
            else:
                name = "scores"
            if name in datasets:
                raise ValueError(f"Unexpected second distinct {name} collection")
            names[digest] = name
            datasets[name] = collection
        layer = match[1].decode()
        parts.extend([source[start:match.start()].decode(),
                      f'loadMapLayer({layer}, "{names[digest]}", {map_name});'])
        start = match.end()
    parts.append(source[start:].decode())
    return "".join(parts), datasets


def prepare_datasets(datasets):
    fields = datasets["fields"]
    polygons = {f["id"]: f for f in datasets["boundaries"]["features"]}
    if set(polygons) != {f["id"] for f in fields["features"]}:
        raise ValueError("Field locations and boundaries have different IDs")
    rows = {}
    crop_sets = {}
    for field in fields["features"]:
        props = field["properties"]
        if polygons[field["id"]]["properties"] != props:
            raise ValueError(f'Boundary properties differ for field {field["id"]}')
        for key in RECOMMENDATIONS:
            indices = tuple(rows.setdefault(row, len(rows)) for row in table_rows(props[key]))
            props[key] = crop_sets.setdefault(indices, len(crop_sets))
    fields["cropRows"] = list(rows)
    fields["cropSets"] = list(crop_sets)
    datasets["boundaries"] = {key: f["geometry"] for key, f in polygons.items()}


def prepare_page(page, fields):
    # The original CARTO endpoint now serves API-key notices in place of map tiles.
    def muted_basemap(match):
        options = json.loads(match[1])
        options["className"] = "muted-basemap"
        options["attribution"] = "© OpenStreetMap contributors"
        return 'L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", ' + json.dumps(options, ensure_ascii=False) + ')'

    page = re.sub(r'L\.tileLayer\(\s*"https://\{s\}\.basemaps\.cartocdn\.com/light_all/[^"]+",\s*(\{[^\n]+\})\s*\)',
                  muted_basemap, page)
    page = page.replace("CartoDB Light", "OpenStreetMap (muted)")
    credit = r'&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap contributors</a>'
    page = page.replace(r"\u00a9 OpenStreetMap contributors", credit).replace("© OpenStreetMap contributors", credit)
    page = page.replace("Suitable crops fo each climate scenarios", "Suitable crops for each climate scenario")
    page = re.sub(r'^\s*<(?:script|link)\b[^\n]*(?:jquery|bootstrap\.bundle|awesome|bootstrap-glyphicons)[^\n]*$',
                  "", page, flags=re.MULTILINE)
    # Folium adds every basemap at startup. Keep only the visible (last) one active.
    tiles = re.findall(r'var (tile_layer_\w+) = L\.tileLayer\(\s*"https?://', page)
    for layer in tiles[:-1]:
        page = re.sub(rf"{layer}\.addTo\(map_\w+\);", "", page)
    # The radio buttons labelled "off" have no tiles.
    page = re.sub(r'L\.tileLayer\(\s*"",\s*\{[^}]*\}\s*\)', "L.layerGroup()", page)
    page = re.sub(r"\s*function geo_json_\w+_add \(data\) \{[^}]+\}", "", page)
    page = page.replace("handleObject(layer.feature.properties[v])",
                        "mapPopupValue(layer.feature.properties, v)")
    page = re.sub(r"\s*let handleObject = [^;]+;", "", page)
    page = page.replace("div.innerHTML=table;", "renderMapPopup(div, table);")
    page = page.replace('"maxWidth": "100%"',
                        '"maxWidth": 780, "autoPanPaddingTopLeft": [12, 68], "autoPanPaddingBottomRight": [12, 24]')
    lons, lats = zip(*(f["geometry"]["coordinates"] for f in fields["features"]))
    bounds = [[min(lats), min(lons)], [max(lats), max(lons)]]
    scale = re.search(r"L\.control\.scale\(\)\.addTo\((map_\w+)\);", page)
    page = page.replace(scale[0], scale[0] + '\n            if (window.matchMedia("(max-width: 600px)").matches) {\n'
                        + f"                {scale[1]}.fitBounds({json.dumps(bounds)}, "
                        + "{padding: [16, 16], maxZoom: 6, animate: false});\n            }")
    # The export repeats the same popup stylesheet for each data layer.
    styles = set()

    def first_style(match):
        css = match[0]
        if css in styles:
            return ""
        styles.add(css)
        return css

    page = re.sub(r"<style>.*?</style>", first_style, page, flags=re.DOTALL)
    page = page.replace("<html>", '<html lang="en">', 1)
    page = page.replace("<head>", '<head>\n    <title>Future Fields · Interactive map</title>', 1)
    page = page.replace("initial-scale=1.0, maximum-scale=1.0, user-scalable=no",
                        "initial-scale=1.0")
    page = page.replace("</head>", '<link rel="stylesheet" href="viewer.css">\n</head>', 1)
    page = page.replace('id="legend-toggle"', 'id="legend-toggle" aria-controls="legend-content"', 1)
    status = ('<div id="map-status" role="status" hidden>'
              '<span></span> <button type="button" hidden>Retry</button></div>\n'
              '<noscript>Enable JavaScript to explore the map.</noscript>\n'
              '<script src="viewer.js"></script>')
    page = page.replace("</body>", status, 1).replace("</html>", "</body>\n</html>", 1)
    page = page.replace("<!DOCTYPE html>", "<!DOCTYPE html>\n<!-- Generated from the Folium export by scripts/prepare_web_map.py. -->", 1)
    return "\n".join(line.rstrip() for line in page.splitlines()) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="Folium HTML from the mapping notebook")
    args = parser.parse_args()
    with args.export.open("rb") as handle, mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as source:
        page, datasets = split_collections(source)
    prepare_datasets(datasets)
    for name, data in datasets.items():
        target = DESTINATION / f"{name}.json"
        with target.open("w", encoding="utf-8") as output:
            json.dump(data, output, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (DESTINATION / "index.html").write_text(prepare_page(page, datasets["fields"]), encoding="utf-8")


if __name__ == "__main__":
    main()
