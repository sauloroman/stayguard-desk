"""Download the official Hotel Booking Demand dataset (CC BY 4.0) to data/raw/."""

from pathlib import Path
import urllib.request
import pandas as pd

DATASET_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/master/"
    "data/2020/2020-02-11/hotels.csv"
)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "hotel_bookings.csv"


def main() -> None:
    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading dataset from:\n  {DATASET_URL}")
    urllib.request.urlretrieve(DATASET_URL, RAW_DATA_PATH)

    df = pd.read_csv(RAW_DATA_PATH)
    size_mb = RAW_DATA_PATH.stat().st_size / (1024 * 1024)
    print(f"Saved to: {RAW_DATA_PATH} ({size_mb:.2f} MB)")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print("Columns:", list(df.columns))


if __name__ == "__main__":
    main()
