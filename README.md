# U.S. vs Canada Travel Advisory Map

A QGIS project for comparing how the United States and Canada rate travel risk by country. The map uses official advisory data, joins it to Natural Earth country polygons, and creates layers for U.S. risk, Canada risk, highest risk, and disagreement.

## Open Existing Data

If `data\processed\travel_advisories.gpkg` already exists, you do not need to rebuild anything.

In QGIS:

1. Open `Plugins > Python Console`.
2. Open the editor.
3. Run:

   ```text
   C:\Users\toddk\Downloads\qgis-travel-advisory-map-pixi\scripts\qgis_create_project.py
   ```

This loads the existing GeoPackage as styled QGIS layers and saves:

```text
qgis\travel_advisory_map.qgz
```

After that, open the `.qgz` file directly in QGIS.

## What It Shows

- **Max Risk**: highest level from either the U.S. or Canada.
- **U.S. Advisory**: U.S. State Department advisory level.
- **Canada Advisory**: Travel.gc.ca advisory level.
- **Disagreement**: how far U.S. and Canada ratings differ.

Use the map to find destinations where both countries warn travelers, where one government is stricter than the other, and where regional warnings appear in popup details.

## Screenshots

**Max Risk - highest warning from either country**

![Max risk layer](screenshots/max_travel.PNG)

**U.S. advisory layer**

![U.S. travel advisory layer](screenshots/us_travel.PNG)

**Canada advisory layer**

![Canada travel advisory layer](screenshots/canada_travel.PNG)

**U.S. vs Canada disagreement layer**

![Disagreement layer](screenshots/disagree_travel.PNG)

## Rebuild The Data

From this project folder in PowerShell:

```powershell
.pixi\envs\default\python.exe scripts\build_travel_advisory_gpkg.py
```

This updates:

```text
data\processed\travel_advisories.gpkg
```

Current build output should look like:

```text
parse_usa: 219 matched rows
parse_canada: 225 matched rows
Countries with 2 source(s): 169
LASTEXITCODE=0
```

## Useful QGIS Filters

Countries where both the U.S. and Canada have serious warnings:

```sql
usa_level >= 3 AND canada_level >= 3
```

Countries where Canada is stricter than the U.S.:

```sql
canada_level > usa_level
```

Countries where the U.S. is stricter than Canada:

```sql
usa_level > canada_level
```

Countries where the two governments disagree strongly:

```sql
disagreement >= 2
```

## Advisory Levels

| Level | Meaning |
|---:|---|
| 1 | Normal precautions |
| 2 | Increased / high caution |
| 3 | Reconsider travel / avoid non-essential travel |
| 4 | Do not travel / avoid all travel |

## Data Sources

- U.S. State Department travel advisory table
- Canada Travel.gc.ca advisory pages
- Natural Earth 110m country polygons

## Main Fields

```text
ISO_A3
NAME
usa_level
usa_label
usa_url
usa_updated
canada_level
canada_label
canada_url
canada_updated
canada_regional_note
max_level
min_level
disagreement
sources_count
last_checked_utc
popup_html
```

## Notes

Most governments publish regional advisory areas as text, not machine-readable polygons. This project stores regional warnings in popup fields; country colors are based on country-level advisory ratings.
