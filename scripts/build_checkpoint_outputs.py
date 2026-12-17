from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from greenorbit.analysis.quality import assess_observation_quality
from greenorbit.analysis.statistics import (
    generate_time_series,
    export_statistics_to_list,
)
from greenorbit.config import (
    FARM_KML,
    START_DATE,
    END_DATE,
    ANALYSIS_SCALE,
    MIN_VALID_PIXELS,
    TABLE_DIR,
    FIGURE_DIR,
)
from greenorbit.data.gee import initialize_gee
from greenorbit.data.boundary import process_boundary
from greenorbit.processing.preprocessing import get_processed_collection
from greenorbit.processing.vegetation import calculate_indices


def make_time_series_plot(dataframe, column, title, ylabel, output_path):
    plot_data = dataframe.copy()
    plot_data["date"] = pd.to_datetime(plot_data["date"])

    valid = plot_data[plot_data["observation_status"] == "VALID"]
    limited = plot_data[plot_data["observation_status"] == "LIMITED"]

    fig, ax = plt.subplots(figsize=(10, 5))

    # Plot valid observations as individual points
    if not valid.empty:
        ax.scatter(
            valid["date"],
            valid[column],
            marker="o",
            s=65,
            label="VALID observations"
        )

    # Plot limited observations separately
    if not limited.empty:
        ax.scatter(
            limited["date"],
            limited[column],
            marker="x",
            s=80,
            label="LIMITED observations"
        )

    ax.set_title(title)
    ax.set_xlabel("Acquisition date")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)

def main():
    initialize_gee()

    boundary = process_boundary(FARM_KML)

    collection = get_processed_collection(
        boundary["ee_geometry"], START_DATE, END_DATE
    ).map(calculate_indices)

    statistics = generate_time_series(
        collection,
        boundary["ee_geometry"],
        scale=ANALYSIS_SCALE,
    )

    results = export_statistics_to_list(statistics)
    records = [feature["properties"] for feature in results]

    if not records:
        raise RuntimeError("Earth Engine returned no statistics records.")

    dataframe = pd.DataFrame(records)

    required = [
        "date", "NDVI_mean", "NDVI_stdDev", "NDVI_count",
        "NDMI_mean", "NDMI_stdDev", "NDMI_count",
    ]
    missing = [column for column in required if column not in dataframe.columns]
    if missing:
        raise RuntimeError(f"Statistics output is missing columns: {missing}")

    dataframe = dataframe[required].copy()
    dataframe["date"] = pd.to_datetime(dataframe["date"], errors="coerce")
    dataframe = dataframe.sort_values("date").reset_index(drop=True)

    dataframe = assess_observation_quality(
        dataframe, min_valid_pixels=MIN_VALID_PIXELS
    )

    csv_path = TABLE_DIR / "farm_satellite_statistics.csv"
    dataframe.to_csv(csv_path, index=False, date_format="%Y-%m-%d")

    quality_path = TABLE_DIR / "observation_quality_summary.csv"
    quality_summary = (
        dataframe["observation_status"]
        .value_counts()
        .reindex(["VALID", "LIMITED", "NO_DATA"], fill_value=0)
        .rename_axis("observation_status")
        .reset_index(name="acquisition_count")
    )
    quality_summary.to_csv(quality_path, index=False)

    make_time_series_plot(
        dataframe,
        "NDVI_mean",
        "Farm-level NDVI over time",
        "Mean NDVI",
        FIGURE_DIR / "ndvi_time_series.png",
    )
    make_time_series_plot(
        dataframe,
        "NDMI_mean",
        "Farm-level NDMI over time",
        "Mean NDMI",
        FIGURE_DIR / "ndmi_time_series.png",
    )

    print("\nObservation quality:")
    print(quality_summary.to_string(index=False))

    print("\nSaved:")
    print(csv_path)
    print(quality_path)
    print(FIGURE_DIR / "ndvi_time_series.png")
    print(FIGURE_DIR / "ndmi_time_series.png")

    print(
        "\nNote: the VALID threshold is an initial engineering threshold. "
        "These indices are indicators, not confirmed crop-stress diagnoses."
    )


if __name__ == "__main__":
    main()
