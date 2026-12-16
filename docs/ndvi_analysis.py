import ee
import geemap
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely import force_2d

#Initialize GEE
ee.Initialize(project="greenorbit-510515")
print("Google Earth Engine initialized!")

#Read farm boundary
farm = gpd.read_file("GreenOrbit.kml", driver="KML")
print(farm)

#Inspect farm boundary

print("\nGeometry type:", farm.geometry.iloc[0].geom_type)
print("Coordinate System:", farm.crs)
print("Area in hectares:", farm.to_crs(epsg=32643).geometry.area.iloc[0]/10000)

#Convert from farm polygon to Earth Engine Geometry
farm_geometry = farm.geometry.iloc[0]

#Remove the Z-coordinate(elevation)
farm_geometry_2d = force_2d(farm_geometry)

#Convert to Earth Engine geometry
coordinates = list(farm_geometry_2d.exterior.coords)

ee_geometry = ee.Geometry.Polygon([coordinates])

print("\nFarm polygon converted to Earth Engine geometry!")
print("Farm area (sq. metres):", ee_geometry.area().getInfo())

#Retrieve Sentinel-2 imagery
s2_collection = (
    ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
    .filterBounds(ee_geometry)
    .filterDate(
        ee.Date("2026-06-01"),
        ee.Date("2026-10-01")
    )
)

#Count available images
image_count = s2_collection.size().getInfo()
print("\nTotal Sentinel-2 images:", image_count)

#Inspect image dates and cloud coverage
image_list = s2_collection.toList(s2_collection.size())

for i in range(image_count):
    image = ee.Image(image_list.get(i))

    date = ee.Date(image.get("system:time_start")).format("YYYY-MM-dd")

    cloud_percentage = image.get("CLOUDY_PIXEL_PERCENTAGE")

    print(
        "Image:", i+1,
        "| Date:", date.getInfo(),
        "| Cloudiness:", cloud_percentage.getInfo(), "%"
    )

# Cloud and cloud-shadow masking
def mask_clouds(image):

    scl = image.select("SCL")

    cloud_mask = (
        scl.neq(3)
        .And(scl.neq(8))
        .And(scl.neq(9))
        .And(scl.neq(10))
        .And(scl.neq(11))
        .And(scl.neq(0))
        .And(scl.neq(1))
    )

    return image.updateMask(cloud_mask)

# Apply cloud masking to the image collection
s2_masked = s2_collection.map(mask_clouds)

print("\nCloud masking applied successfully!")
print("Images after masking:", s2_masked.size().getInfo())

# Calculate NDVI for each image
def calculate_ndvi(image):
    ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")

    return ndvi.copyProperties(image, ["system:time_start"])


# Apply NDVI calculation to all images
ndvi_collection = s2_masked.map(calculate_ndvi)

print("\nNDVI calculation completed!")
print("NDVI images:", ndvi_collection.size().getInfo())

# Calculate farm-level NDVI statistics

def calculate_farm_stats(image):

    mean_stats = image.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=ee_geometry,
        scale=10,
        maxPixels=1e9
    )

    pixel_stats = image.reduceRegion(
        reducer=ee.Reducer.count(),
        geometry=ee_geometry,
        scale=10,
        maxPixels=1e9
    )

    return ee.Feature(None, {
        "date": ee.Date(
            image.get("system:time_start")
        ).format("YYYY-MM-dd"),

        "mean_NDVI": mean_stats.get("NDVI"),
        "valid_pixels": pixel_stats.get("NDVI")
    })

# Create a table of farm-level NDVI values
ndvi_stats = ee.FeatureCollection(
    ndvi_collection.map(calculate_farm_stats)
)

print("\nFarm-level NDVI statistics calculated!")
print("Number of records:", ndvi_stats.size().getInfo())

# Retrieve farm-level NDVI results
stats_list = ndvi_stats.getInfo()["features"]

print("\nDate-wise Farm NDVI Results:\n")

for feature in stats_list:
    properties = feature["properties"]

    print(
        "Date:", properties["date"],
        "| Mean NDVI:", properties.get("mean_NDVI"),
        "| Valid pixels:", properties.get("valid_pixels")
    )

# Create NDVI timeline graph
import pandas as pd

records = []

for feature in stats_list:
    properties = feature["properties"]

    ndvi_value = properties.get("mean_NDVI")
    valid_pixels = properties.get("valid_pixels", 0)

    if ndvi_value is not None and valid_pixels >= 50:
        records.append({
            "date": properties["date"],
            "mean_NDVI": ndvi_value
        })

df = pd.DataFrame(records)

df["date"] = pd.to_datetime(df["date"])

df = df.sort_values("date")

plt.figure(figsize=(10, 5))

plt.plot(
    df["date"],
    df["mean_NDVI"],
    marker="o"
)

plt.title("GreenOrbit - Farm NDVI Timeline")
plt.xlabel("Date")
plt.ylabel("Mean NDVI")

plt.ylim(-1, 1)
plt.grid(True)

plt.tight_layout()

plt.savefig("ndvi_timeline.png", dpi=300)

plt.show()

print("\nNDVI timeline saved as ndvi_timeline.png")

# Create NDVI map for 27 September 2026
september_image = ndvi_collection.filterDate(
    "2026-09-27",
    "2026-09-28"
).first().clip(ee_geometry)

# Create interactive map
Map = geemap.Map(center=[18.211, 76.327], zoom=19)

# Display NDVI
Map.addLayer(
    september_image,
    {
        "min": -0.2,
        "max": 0.8,
        "palette": ["brown", "yellow", "lightgreen", "darkgreen"]
    },
    "NDVI - 27 September 2026"
)

# Display farm boundary
boundary = ee.Image().paint(ee_geometry, 1, 3)

Map.addLayer(
    boundary,
    {"palette": ["red"]},
    "Farm Boundary"
)

# Save interactive map
Map.to_html("ndvi_map.html")

print("\nNDVI map saved as ndvi_map.html")

# Export farm-level NDVI statistics to CSV
csv_records = []

for feature in stats_list:
    properties = feature["properties"]

    csv_records.append({
        "date": properties.get("date"),
        "mean_NDVI": properties.get("mean_NDVI"),
        "valid_pixels": properties.get("valid_pixels")
    })

stats_df = pd.DataFrame(csv_records)

stats_df.to_csv("farm_ndvi_statistics.csv", index=False)

print("\nCSV exported successfully!")

# Export NDVI raster as GeoTIFF
geemap.ee_export_image(
    september_image,
    filename="farm_ndvi_2026-09-27.tif",
    scale=10,
    region=ee_geometry,
    crs="EPSG:32643",
    file_per_band=False
)

print("\nGeoTIFF exported successfully!")