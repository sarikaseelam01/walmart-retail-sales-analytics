"""Download public mirrors of the Walmart Recruiting Kaggle dataset.

Original publisher: Walmart/Kaggle competition. See README for attribution,
licensing and competition-terms caution. Raw files are not committed.
"""
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
BASE = ("https://raw.githubusercontent.com/NaramCharan/"
        "Walmart-Store-Weekly-Sales-Forecasting/main/"
        "walmart-recruiting-store-sales-forecasting/Data/")
DEST = ROOT / "data" / "raw"


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for filename in ("train.csv", "features.csv", "stores.csv"):
        path = DEST / filename
        if not path.exists():
            print("Downloading", filename)
            urlretrieve(BASE + filename, path)
        else:
            print("Already present:", filename)
    print("Source files ready in", DEST)


if __name__ == "__main__":
    main()
