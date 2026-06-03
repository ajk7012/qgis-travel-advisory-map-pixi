#!/usr/bin/env bash
set -e
python scripts/build_travel_advisory_gpkg.py
echo
echo "GeoPackage created. Now open QGIS and run scripts/qgis_create_project.py from the QGIS Python Console."
