"""
Create a styled QGIS project with duplicate travel-advisory layers.

How to run:
1. Build the GeoPackage first:
   python scripts/build_travel_advisory_gpkg.py

2. In QGIS:
   Plugins > Python Console > Open this script > Run

It saves:
   qgis/travel_advisory_map.qgz
"""

from pathlib import Path

from qgis.PyQt.QtGui import QColor
from qgis.core import (
    QgsApplication,
    QgsCategorizedSymbolRenderer,
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsMapLayer,
    QgsPalLayerSettings,
    QgsProject,
    QgsRendererCategory,
    QgsTextFormat,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
)


# Change this if you moved the project folder.
PROJECT_ROOT = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.home() / "qgis-travel-advisory-map-complete"

GPKG = PROJECT_ROOT / "data" / "processed" / "travel_advisories.gpkg"
OUT_PROJECT = PROJECT_ROOT / "qgis" / "travel_advisory_map.qgz"


STYLE_CONFIGS = [
    {
        "name": "Max Risk - All Governments",
        "field": "max_level",
        "visible": True,
        "opacity": 0.80,
    },
    {
        "name": "United States Advisory",
        "field": "usa_level",
        "visible": False,
        "opacity": 0.80,
    },
    {
        "name": "Canada Advisory",
        "field": "canada_level",
        "visible": False,
        "opacity": 0.80,
    },
    {
        "name": "Government Disagreement Score",
        "field": "disagreement",
        "visible": False,
        "opacity": 0.85,
    },
]

LEVEL_COLORS = {
    1: ("#2ca25f", "1 - Normal precautions"),
    2: ("#ffe066", "2 - Increased / high caution"),
    3: ("#fdae61", "3 - Reconsider / avoid non-essential"),
    4: ("#d7191c", "4 - Do not travel / avoid all travel"),
}

DISAGREE_COLORS = {
    0: ("#f7f7f7", "0 - Governments agree"),
    1: ("#fee08b", "1 - Small disagreement"),
    2: ("#f46d43", "2 - Major disagreement"),
    3: ("#a50026", "3 - Extreme disagreement"),
}


def make_fill(color_hex: str, opacity: float = 0.80) -> QgsFillSymbol:
    symbol = QgsFillSymbol.createSimple({
        "color": color_hex,
        "outline_color": "#555555",
        "outline_width": "0.15",
    })
    symbol.setOpacity(opacity)
    return symbol


def apply_categorized_style(layer: QgsVectorLayer, field: str, opacity: float) -> None:
    color_map = DISAGREE_COLORS if field == "disagreement" else LEVEL_COLORS
    categories = []
    for value, (color, label) in color_map.items():
        categories.append(QgsRendererCategory(value, make_fill(color, opacity), label))

    # Null / no data category
    categories.append(QgsRendererCategory(None, make_fill("#d9d9d9", 0.35), "No data"))

    renderer = QgsCategorizedSymbolRenderer(field, categories)
    layer.setRenderer(renderer)
    layer.triggerRepaint()


def apply_labels(layer: QgsVectorLayer) -> None:
    settings = QgsPalLayerSettings()
    settings.fieldName = "NAME"
    settings.enabled = True

    text_format = QgsTextFormat()
    text_format.setSize(8)
    text_format.setColor(QColor("#222222"))
    settings.setFormat(text_format)

    layer.setLabelsEnabled(True)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))


def configure_map_tip(layer: QgsVectorLayer) -> None:
    # QGIS reads this for map tips when map tips are enabled.
    layer.setMapTipTemplate('[% "popup_html" %]')


def create_project() -> None:
    if not GPKG.exists():
        raise FileNotFoundError(f"GeoPackage not found: {GPKG}. Run build_travel_advisory_gpkg.py first.")

    project = QgsProject.instance()
    project.clear()
    project.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))

    added_layers = []
    uri = f"{GPKG}|layername=travel_advisories"

    for cfg in STYLE_CONFIGS:
        layer = QgsVectorLayer(uri, cfg["name"], "ogr")
        if not layer.isValid():
            raise RuntimeError(f"Layer failed to load from {uri}")

        apply_categorized_style(layer, cfg["field"], cfg["opacity"])
        configure_map_tip(layer)

        if cfg["name"] == "Max Risk - All Governments":
            apply_labels(layer)

        project.addMapLayer(layer)
        added_layers.append(layer)

    # Control visibility in the layer tree after adding layers.
    root = project.layerTreeRoot()
    for layer, cfg in zip(added_layers, STYLE_CONFIGS):
        node = root.findLayer(layer.id())
        if node:
            node.setItemVisibilityChecked(cfg["visible"])

    # Add helpful project metadata.
    project.setTitle("Multi-Government Travel Advisory Map")
    project.writeEntry("Travel Advisory Map", "description", "Official government travel advisory comparison map.")
    project.write(str(OUT_PROJECT))
    print(f"Saved QGIS project: {OUT_PROJECT}")


create_project()
