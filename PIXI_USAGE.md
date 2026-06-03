# Pixi Usage

## Install dependencies

```bash
pixi install
```

## Build the travel advisory GeoPackage

```bash
pixi run build
```

## Rebuild from scratch

```bash
pixi run rebuild
```

## Open in QGIS

The GeoPackage can be opened directly:

```text
data/processed/travel_advisories.gpkg
```

To create the styled QGIS project, use QGIS itself:

1. Open QGIS.
2. Plugins > Python Console.
3. Run `scripts/qgis_create_project.py`.

This is necessary because PyQGIS usually comes from the QGIS desktop install, not the Pixi Python environment.
