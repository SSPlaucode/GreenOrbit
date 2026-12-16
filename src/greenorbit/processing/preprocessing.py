import ee

from greenorbit.config import SENTINEL_COLLECTION


def mask_clouds(image):
    """
    Mask clouds, cloud shadows and defective pixels
    using Sentinel-2 Scene Classification Layer.
    """

    scl = image.select("SCL")

    # Retain vegetation, bare soil, water and unclassified
    # pixels. Remove cloud, shadow, snow and defective pixels.
    mask = (
        scl.neq(1)    # Saturated/defective
        .And(scl.neq(3))   # Cloud shadows
        .And(scl.neq(8))   # Medium probability clouds
        .And(scl.neq(9))   # High probability clouds
        .And(scl.neq(10))  # Cirrus
        .And(scl.neq(11))  # Snow/ice
    )

    return image.updateMask(mask)


def get_processed_collection(geometry, start_date, end_date):
    """
    Retrieve and preprocess Sentinel-2 imagery.
    """

    collection = (
        ee.ImageCollection(SENTINEL_COLLECTION)
        .filterBounds(geometry)
        .filterDate(start_date, end_date)
        .map(mask_clouds)
    )

    return collection