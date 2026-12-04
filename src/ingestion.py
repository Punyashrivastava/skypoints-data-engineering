from pathlib import Path
import pandas as pd

# Location of source files
RAW_DATA_PATH = (
    Path(__file__).resolve().parents[1] / "data" / "raw"
)


def read_source_files():

    india_df = pd.read_excel(RAW_DATA_PATH / "IND.xlsx")
    usa_df = pd.read_excel(RAW_DATA_PATH / "USA.xlsx")
    australia_df = pd.read_excel(RAW_DATA_PATH / "AUS.xlsx")

    print("\nIndia Member Data:")
    print(india_df)
    print("Columns:", india_df.columns.tolist())
    print("Total Records:", len(india_df))

    print("\nUSA Member Data:")
    print(usa_df)
    print("Columns:", usa_df.columns.tolist())
    print("Total Records:", len(usa_df))

    print("\nAustralia Member Data:")
    print(australia_df)
    print("Columns:", australia_df.columns.tolist())
    print("Total Records:", len(australia_df))

    return india_df, usa_df, australia_df


if __name__ == "__main__":
    read_source_files()