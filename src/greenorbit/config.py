import os
from pathlib import Path

# Project root
ROOT_DIR = Path(__file__).resolve().parents[2]

# Google Earth Engine
GEE_PROJECT = os.getenv("EE_PROJECT_ID")

if not GEE_PROJECT:
    raise EnvironmentError(
        "Set the EE_PROJECT_ID environment variable."
    )

# Input data
FARM_KML = ROOT_DIR / "data" / "input" / "GreenOrbit.kml"

# Satellite analysis period
START_DATE = "2026-06-01"
END_DATE = "2026-10-01"

# Satellite collection
SENTINEL_COLLECTION = "COPERNICUS/S2_SR_HARMONIZED"

# Processing parameters
ANALYSIS_SCALE = 10
MIN_VALID_PIXELS = 50
EXPORT_CRS = "EPSG:32643"

# Output directories
OUTPUT_DIR = ROOT_DIR / "outputs"

MAP_DIR = OUTPUT_DIR / "maps"
FIGURE_DIR = OUTPUT_DIR / "figures"
TABLE_DIR = OUTPUT_DIR / "tables"
RASTER_DIR = OUTPUT_DIR / "rasters"

for directory in [
    MAP_DIR, FIGURE_DIR, TABLE_DIR, RASTER_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)