import ee
import pandas as pd

from greenorbit.data.gee import initialize_gee
from greenorbit.data.boundary import process_boundary

from greenorbit.processing.preprocessing import get_processed_collection
from greenorbit.processing.vegetation import calculate_indices

from greenorbit.analysis.statistics import (
    generate_time_series,
    export_statistics_to_list
)

from greenorbit.analysis.baseline import create_temporal_baseline

from greenorbit.config import FARM_KML, START_DATE, END_DATE


def main():

    initialize_gee()

    boundary = process_boundary(FARM_KML)

    collection = get_processed_collection(
        boundary["ee_geometry"],
        START_DATE,
        END_DATE
    )

    collection = collection.map(calculate_indices)

    statistics = generate_time_series(
        collection,
        boundary["ee_geometry"],
        scale=20
    )

    results = export_statistics_to_list(statistics)

    records = [
        feature["properties"]
        for feature in results
    ]

    dataframe = pd.DataFrame(records)

    print("\nFarm-level statistics:")
    print(dataframe.to_string(index=False))

    dataframe = create_temporal_baseline(
        dataframe,
        index="NDVI_mean"
    )

    print("\nTemporal baseline:")

    print(dataframe[
        [
            "date",
            "NDVI_mean",
            "NDVI_mean_baseline",
            "NDVI_mean_deviation"
        ]
    ].to_string(index=False))


if __name__ == "__main__":
    main()