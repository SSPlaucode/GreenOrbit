import ee


def calculate_ndvi(image):
    """
    Calculate Normalized Difference Vegetation Index.
    """

    ndvi = image.normalizedDifference(
        ["B8", "B4"]
    ).rename("NDVI")

    return image.addBands(ndvi)


def calculate_ndmi(image):
    """
    Calculate Normalized Difference Moisture Index.

    Uses Sentinel-2 B8 (NIR) and B11 (SWIR).
    """

    ndmi = image.normalizedDifference(
        ["B8", "B11"]
    ).rename("NDMI")

    return image.addBands(ndmi)


def calculate_indices(image):
    """
    Calculate NDVI and NDMI.
    """

    image = calculate_ndvi(image)
    image = calculate_ndmi(image)

    return image