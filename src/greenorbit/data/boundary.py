import ee
import geopandas as gpd

from shapely import force_2d
from shapely.geometry import mapping


def load_farm_boundary(kml_path):
    """
    Load farm boundary from KML.
    """

    farm = gpd.read_file(kml_path, driver="KML")

    if farm.empty:
        raise ValueError("No farm geometry found in KML.")

    if farm.crs is None:
        raise ValueError("Farm boundary has no CRS.")

    geometry = farm.geometry.iloc[0]

    if geometry.geom_type not in ["Polygon", "MultiPolygon"]:
        raise ValueError(
            f"Unsupported geometry: {geometry.geom_type}"
        )

    geometry = force_2d(geometry)

    return farm, geometry


def calculate_farm_area(farm):
    """
    Calculate farm area in hectares.
    """

    projected = farm.to_crs(epsg=32643)

    area = projected.geometry.area.sum() / 10000

    return area


def convert_to_ee_geometry(geometry):
    """
    Convert Shapely geometry into Earth Engine geometry.
    """

    geometry_2d = force_2d(geometry)

    geojson = mapping(geometry_2d)

    return ee.Geometry(geojson)


def process_boundary(kml_path):
    """
    Complete farm boundary processing.
    """

    farm, geometry = load_farm_boundary(kml_path)

    area = calculate_farm_area(farm)

    ee_geometry = convert_to_ee_geometry(geometry)

    print("Farm boundary loaded successfully.")
    print("Geometry:", geometry.geom_type)
    print("Area:", round(area, 4), "hectares")

    return {
        "farm": farm,
        "geometry": geometry,
        "ee_geometry": ee_geometry,
        "area_hectares": area
    }