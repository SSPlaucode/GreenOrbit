import pandas as pd


def assess_observation_quality(dataframe, min_valid_pixels=40):
    """
    Classify each acquisition using the number of valid farm pixels.

    The threshold is an initial engineering choice, not a scientifically
    validated threshold. NDVI and NDMI counts are checked independently.
    """
    result = dataframe.copy()

    for column in ("NDVI_count", "NDMI_count"):
        if column not in result.columns:
            raise ValueError(f"Missing required column: {column}")

        result[column] = pd.to_numeric(result[column], errors="coerce").fillna(0)

    ndvi_count = result["NDVI_count"]
    ndmi_count = result["NDMI_count"]

    no_data = (ndvi_count <= 0) | (ndmi_count <= 0)
    valid = (ndvi_count >= min_valid_pixels) & (ndmi_count >= min_valid_pixels)

    result["observation_status"] = "LIMITED"
    result.loc[no_data, "observation_status"] = "NO_DATA"
    result.loc[valid, "observation_status"] = "VALID"

    result["quality_threshold_pixels"] = min_valid_pixels
    return result
