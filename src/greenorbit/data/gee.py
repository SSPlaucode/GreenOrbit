import ee

from greenorbit.config import GEE_PROJECT


def initialize_gee():
    """
    Initialize Google Earth Engine.
    """

    try:
        ee.Initialize(project=GEE_PROJECT)
        print("Google Earth Engine initialized successfully!")

    except Exception as error:
        raise RuntimeError(
            f"Earth Engine initialization failed: {error}"
        )


def get_sentinel_collection(geometry, start_date, end_date):
    """
    Retrieve Sentinel-2 Surface Reflectance imagery.
    """

    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(geometry)
        .filterDate(start_date, end_date)
    )

    return collection