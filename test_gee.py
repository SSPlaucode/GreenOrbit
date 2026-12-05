import ee

try:
    ee.Initialize(project="greenorbit-510515")

    print("Google Earth Engine connected successfully!")

    image = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")

    print("Sentinel-2 collection accessible.")

    total_images = image.size().getInfo()
    print("Total images:", total_images)

except Exception as e:
    print("GEE connection failed!")
    print(e)