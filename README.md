# MMAP Atlas

An open-source, public-benefit nationwide GIS directory and interactive web map built on open formats (GeoJSON, KML, and OpenStreetMap).

## Repository Structure

- `data/states/` — State-level GeoJSON datasets (starting with `ri.geojson`).
- `data/kml/` — Matching KML exports for Google Earth and desktop GIS tools (`ri.kml`).
- `data/states.json` — Active state dataset manifest consumed by the web map.
- `schema/facility.schema.json` — JSON Schema enforcing consistent attribute and coordinate formatting.
- `scripts/validate_data.py` — Automated validation script run on pull requests via GitHub Actions.
- `src/index.html` — Lightweight Leaflet/OpenStreetMap web viewer.
- `.github/CODEOWNERS` — Governance rules requiring maintainer approval for protected paths and state datasets.

## License

- **Code & Scripts (`src/`, `scripts/`):** Licensed under the [MIT License](LICENSE).
- **GIS Datasets (`data/`):** Licensed under [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/).
