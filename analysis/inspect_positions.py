
import pandas as pd
from pathlib import Path

# Locate dataset
DATASET_PATH = Path("dataset/AMOVFLY-Dataset-main")
TARGET_FILE = "UavY_P200A20VarS4_2.csv"

csv_files = list(DATASET_PATH.rglob(TARGET_FILE))

if not csv_files:
    print("ERROR: Dataset not found!")
    raise SystemExit

df = pd.read_csv(csv_files[0])

print("=" * 60)
print("GPS POSITION DATA ANALYSIS")
print("=" * 60)

# Relevant columns
columns = [
    "time",
    "gps_x", "gps_y", "gps_z",
    "real_lat", "real_long",
    "aim_lat", "aim_long", "aim_z"
]

available = [c for c in columns if c in df.columns]

# 1. Position data overview
print("\n1. POSITION DATA OVERVIEW")
print("-" * 40)
print(df[available].describe().to_string())

# 2. Zero values
print("\n2. ZERO VALUE CHECK")
print("-" * 40)

for column in available:
    if column != "time":
        zero_count = (df[column] == 0).sum()
        print(f"{column}: {zero_count} zero values")

# 3. First 10 records
print("\n3. FIRST 10 POSITION RECORDS")
print("-" * 40)
print(df[available].head(10).to_string(index=False))

# 4. Records with zero aim_lat
if "aim_lat" in df.columns:
    print("\n4. RECORDS WHERE aim_lat IS ZERO")
    print("-" * 40)

    zero_aim = df[df["aim_lat"] == 0]

    print("Number of records:", len(zero_aim))
    print(zero_aim[available].head(10).to_string(index=False))

# 5. Save report
output = Path("analysis/position_preview.txt")

with open(output, "w", encoding="utf-8") as f:
    f.write("GPS POSITION DATA ANALYSIS\n")
    f.write("=" * 50 + "\n")

    f.write("\nPOSITION DATA OVERVIEW\n")
    f.write(df[available].describe().to_string())

    f.write("\n\nZERO VALUE CHECK\n")
    for column in available:
        if column != "time":
            f.write(
                f"\n{column}: {(df[column] == 0).sum()}"
            )

    f.write("\n\nFIRST 10 POSITION RECORDS\n")
    f.write(df[available].head(10).to_string(index=False))

    if "aim_lat" in df.columns:
        f.write("\n\nRECORDS WHERE aim_lat IS ZERO\n")
        f.write(
            df[df["aim_lat"] == 0][available]
            .head(10).to_string(index=False)
        )

print("\n" + "=" * 60)
print("POSITION INSPECTION COMPLETE!")
print("Report saved to:", output)
print("=" * 60)
