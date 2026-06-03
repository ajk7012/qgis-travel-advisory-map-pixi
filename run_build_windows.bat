@echo off
REM Run this from the project folder after installing Python dependencies.
python scripts\build_travel_advisory_gpkg.py
echo.
echo GeoPackage created. Now open QGIS and run scripts\qgis_create_project.py from the QGIS Python Console.
pause
