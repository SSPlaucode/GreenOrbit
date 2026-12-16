from greenorbit.data.gee import initialize_gee
from greenorbit.data.gee import get_sentinel_collection

from greenorbit.data.boundary import process_boundary

from greenorbit.config import (
    FARM_KML,
    START_DATE,
    END_DATE
)


def main():

    initialize_gee()

    boundary = process_boundary(FARM_KML)

    collection = get_sentinel_collection(
        boundary["ee_geometry"],
        START_DATE,
        END_DATE
    )

    print(
        "Available Sentinel-2 images:",
        collection.size().getInfo()
    )

    print("\nGreenOrbit connection test successful!")


if __name__ == "__main__":
    main()