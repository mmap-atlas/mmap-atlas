import base64
import json
import os
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

def build_kml(state_name, state_code, features):
    kml = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
    doc = ET.SubElement(kml, "Document")
    ET.SubElement(doc, "name").text = f"MMAP Atlas — {state_name} ({state_code})"

    for feat in features:
        props = feat["properties"]
        coords = feat["geometry"]["coordinates"]
        pm = ET.SubElement(doc, "Placemark")
        ET.SubElement(pm, "name").text = props["name"]
        ET.SubElement(pm, "description").text = (
            f"ID: {props['id']} | {props['address']}, {props['city']}, "
            f"{props['state']} {props['zip']} | County: {props['county']}"
        )
        pt = ET.SubElement(pm, "Point")
        ET.SubElement(pt, "coordinates").text = f"{coords[0]},{coords[1]},0"

    raw_xml = ET.tostring(kml, encoding="utf-8")
    return minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8").decode("utf-8")

def main():
    state_code = os.environ["STATE_CODE"].strip().upper()
    state_name = os.environ["STATE_NAME"].strip()
    raw_payload = os.environ["GEOJSON_PAYLOAD"].strip()

    if not raw_payload.startswith("{"):
        raw_payload = base64.b64decode(raw_payload).decode("utf-8")

    code_lower = state_code.lower()
    data = json.loads(raw_payload)

    if data.get("type") != "FeatureCollection" or not isinstance(data.get("features"), list):
        sys.exit("Error: Payload must be a valid GeoJSON FeatureCollection.")

    geojson_rel = f"data/states/{code_lower}.geojson"
    kml_rel = f"data/kml/{code_lower}.kml"

    os.makedirs("data/states", exist_ok=True)
    os.makedirs("data/kml", exist_ok=True)

    with open(geojson_rel, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    kml_content = build_kml(state_name, state_code, data["features"])
    with open(kml_rel, "w", encoding="utf-8") as f:
        f.write(kml_content)

    states_path = "data/states.json"
    with open(states_path, "r", encoding="utf-8") as f:
        registry = json.load(f)

    entry = {
        "code": state_code,
        "name": state_name,
        "geojson": geojson_rel,
        "kml": kml_rel,
        "count": len(data["features"]),
    }

    existing = [s for s in registry["states"] if s["code"].upper() != state_code]
    existing.append(entry)
    existing.sort(key=lambda x: x["name"])
    registry["states"] = existing

    with open(states_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Ingested {len(data['features'])} features for {state_name} ({state_code}).")

if __name__ == "__main__":
    main()
