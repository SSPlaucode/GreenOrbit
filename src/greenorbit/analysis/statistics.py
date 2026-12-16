import ee


def calculate_image_statistics(image, geometry, scale=20):

    date = image.date().format("YYYY-MM-dd")

    stats = image.select(["NDVI", "NDMI"]).reduceRegion(
        reducer=ee.Reducer.mean().combine(
            reducer2=ee.Reducer.stdDev(),
            sharedInputs=True
        ).combine(
            reducer2=ee.Reducer.count(),
            sharedInputs=True
        ),
        geometry=geometry,
        scale=scale,
        maxPixels=1e9
    )

    return ee.Feature(None, stats).set({
        "date": date,
        "system_time": image.get("system:time_start")
    })


def generate_time_series(collection, geometry, scale=20):

    image_list = collection.toList(collection.size())

    features = image_list.map(
        lambda item: calculate_image_statistics(
            ee.Image(item), geometry, scale
        )
    )

    return ee.FeatureCollection(features)


def export_statistics_to_list(feature_collection):

    return feature_collection.getInfo()["features"]