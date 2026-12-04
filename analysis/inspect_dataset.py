
import pandas as pd
from pathlib import Path

# Locate the selected dataset file
DATASET_PATH = Path("dataset/AMOVFLY-Dataset-main")
TARGET_FILE = "UavY_P200A20VarS4_2.csv"

print("=" * 55)
print("ENGINEERING DATA ANALYTICS - DATASET INSPECTION")
print("=" * 55)

csv_files = list(DATASET_PATH.rglob(TARGET_FILE))

if not csv_files:
    print("\nERROR: Dataset file not found!")
    print("Check the location of your AMOVFLY-Dataset-main folder.")
else:
    file_path = csv_files[0]

    print("\nDATASET FOUND!")
    print("File location:", file_path)

    # Load dataset
    df = pd.read_csv(file_path)

    # Basic information
    print("\n1. DATASET OVERVIEW")
    print("-" * 40)
    print("Number of rows:", len(df))
    print("Number of columns:", len(df.columns))
    print("Dataset size:", df.shape)

    # Column names
    print("\n2. COLUMN NAMES")
    print("-" * 40)

    for column in df.columns:
        print("-", column)

    # Data types
    print("\n3. DATA TYPES")
    print("-" * 40)
    print(df.dtypes)

    # First five records
    print("\n4. FIRST FIVE RECORDS")
    print("-" * 40)
    print(df.head().to_string())

    # Missing values
    print("\n5. MISSING VALUES")
    print("-" * 40)
    print(df.isnull().sum())

    # Descriptive statistics
    print("\n6. DESCRIPTIVE STATISTICS")
    print("-" * 40)
    print(df.describe().to_string())

    # Check GPS-related columns
    gps_columns = [
        "gps_x", "gps_y", "gps_z",
        "real_lat", "real_long",
        "aim_lat", "aim_long"
    ]

    print("\n7. POSITION DATA CHECK")
    print("-" * 40)

    for column in gps_columns:
        if column in df.columns:
            print(f"\n{column}")
            print("Unique values:", df[column].nunique())
            print("Minimum:", df[column].min())
            print("Maximum:", df[column].max())

    # Save inspection report
    output_path = Path("analysis/dataset_inspection.txt")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write("DATASET INSPECTION REPORT\n")
        file.write("=" * 50 + "\n")
        file.write(f"File: {file_path}\n")
        file.write(f"Rows: {len(df)}\n")
        file.write(f"Columns: {len(df.columns)}\n\n")
        file.write("COLUMN NAMES:\n")
        file.write(str(df.columns.tolist()) + "\n\n")
        file.write("MISSING VALUES:\n")
        file.write(df.isnull().sum().to_string() + "\n\n")
        file.write("DESCRIPTIVE STATISTICS:\n")
        file.write(df.describe().to_string())

    print("\n" + "=" * 55)
    print("INSPECTION COMPLETE!")
    print("Report saved to:", output_path)
    print("=" * 55)
