"""Make future map-layer colors follow the data loaded by the web viewer."""
import json
from pathlib import Path
import re

STYLER = re.compile(r"(function geo_json_\w+_styler\(feature\) \{)\n(.*?)\n        \}", re.S)

def update(page):
    found = set()
    def replace(match):
        popup = re.search(r"let fields = (\[[^\n]+\]);", page[match.end():])
        if not popup:
            return match[0]
        keys = json.loads(popup[1])
        key = keys[-1]
        if key.startswith("Actual_mid_century_"):
            limit = 6 if key.endswith("_Overall") else 1
            style = f'futureFieldsGradient(feature.properties["{key}"], -{limit}, {limit})'
            opacity = 0.8 if limit == 6 else 0.16
        elif (key := next((k for k in keys if k.startswith("jaccard_")), None)):
            style = f'futureFieldsGradient(feature.properties["{key}"], 0, 1)'
            opacity = 0.6
        elif (key := next((k for k in keys if k.startswith("cdl_crops_in_mid_century")), None)):
            if key.endswith("_yes_no"):
                style = f'feature.properties["{key}"] === "Yes" ? "#6495ed" : "#b22222"'
            else:
                scenario = "medium" if "_medium_" in key else "high"
                style = f'feature.properties.mid_century_{scenario}_carbon_cropset_color'
            opacity = 0.6
        else:
            return match[0]
        assert key not in found, key
        found.add(key)
        return match[1] + ('\n            return {color: "grey", fillColor: '
                           + style + f", fillOpacity: {opacity}}};\n        }}")

    result = STYLER.sub(replace, page)
    assert len(found) == 21, found
    return result


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "docs/map/index.html"
    path.write_text(update(path.read_text()))
