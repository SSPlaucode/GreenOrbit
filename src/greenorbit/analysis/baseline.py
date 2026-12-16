import pandas as pd


def create_temporal_baseline(
    dataframe,
    index="NDVI_mean",
    window=3
):

    dataframe = dataframe.copy()

    dataframe["date"] = pd.to_datetime(dataframe["date"])

    dataframe = dataframe.sort_values("date")

    # Keep only observations with valid index values
    valid = dataframe[index].notna()

    dataframe[f"{index}_baseline"] = float("nan")
    dataframe[f"{index}_deviation"] = float("nan")

    valid_values = dataframe.loc[valid, index]

    rolling_baseline = valid_values.rolling(
        window=window,
        min_periods=2
    ).median()

    dataframe.loc[
        valid,
        f"{index}_baseline"
    ] = rolling_baseline

    dataframe.loc[
        valid,
        f"{index}_deviation"
    ] = (
        valid_values.values - rolling_baseline.values
    )

    return dataframe