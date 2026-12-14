import glob
import json
import os
import sys
import xml.etree.ElementTree as ET
from jsonschema import validate, ValidationError

SCHEMA_PATH = "schema/facility.schema.json"
GEOJSON_GLOB = "data/states/*.geojson"

def main():
    if not os.path.exists(SCHEMA_PATH):
        print(f"ERROR: Missing schema at {SCHEMA_PATH}")
        sys.exit(1)

    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema = json.load(f)

    geojson_files = sorted(glob.glob(GEOJSON_GLOB))
    if not geojson_files:
        print("ERROR: No GeoJSON files found in data/states/")
        sys.exit(1)

    seen_ids = set()
    for gj_path in geojson_files:
        print(f"Validating {gj_path}...")
        with open(gj_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        try:
            validate(instance=data, schema=schema)
        except ValidationError as e:
            print(f"SCHEMA ERROR in {gj_path}: {e.message}")
            sys.exit(1)

        for feat in data["features"]:
            props = feat["properties"]
            coords = feat["geometry"]["coordinates"]
            fid = props["id"]
            if fid in seen_ids:
                print(f"DUPLICATE ID ERROR: {fid} in {gj_path}")
                sys.exit(1)
            seen_ids.add(fid)

            if round(coords[0], 5) != round(props["lon"], 5) or round(coords[1], 5) != round(props["lat"], 5):
                print(f"COORDINATE MISMATCH ERROR for {fid}: geometry={coords} vs props=({props['lon']}, {props['lat']})")
                sys.exit(1)

        state_slug = os.path.splitext(os.path.basename(gj_path))[0]
        kml_path = f"data/kml/{state_slug}.kml"
        if not os.path.exists(kml_path):
            print(f"ERROR: Missing matching KML file {kml_path}")
            sys.exit(1)

        try:
            tree = ET.parse(kml_path)
            root = tree.getroot()
            ns = {"kml": "http://www.opengis.net/kml/2.2"}
            placemarks = root.findall(".//kml:Placemark", ns)
            if len(placemarks) != len(data["features"]):
                print(f"COUNT MISMATCH ERROR: {gj_path} has {len(data['features'])} features, {kml_path} has {len(placemarks)} placemarks")
                sys.exit(1)
        except ET.ParseError as e:
            print(f"XML PARSE ERROR in {kml_path}: {e}")
            sys.exit(1)

    print(f"SUCCESS: Validated {len(seen_ids)} records across {len(geojson_files)} state file(s).")

if __name__ == "__main__":
    main()
