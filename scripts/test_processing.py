from greenorbit.data.gee import initialize_gee
from greenorbit.data.boundary import process_boundary

from greenorbit.processing.preprocessing import (
    get_processed_collection
)

from greenorbit.processing.vegetation import (
    calculate_indices
)

from greenorbit.config import (
    FARM_KML,
    START_DATE,
    END_DATE
)


def main():

    initialize_gee()

    boundary = process_boundary(FARM_KML)

    collection = get_processed_collection(
        boundary["ee_geometry"],
        START_DATE,
        END_DATE
    )

    print("\nImages after cloud masking:", collection.size().getInfo())

    indexed_collection = collection.map(calculate_indices)

    first_image = ee_image = indexed_collection.first()

    print("\nAvailable bands:")
    print(first_image.bandNames().getInfo())

    print("\nProcessing test successful!")


if __name__ == "__main__":
    import ee
    main()