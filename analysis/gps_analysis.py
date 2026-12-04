
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. CONFIGURATION
# ==========================================

DATASET_PATH = Path("dataset/AMOVFLY-Dataset-main")
TARGET_FILE = "UavY_P200A20VarS4_2.csv"

OUTPUT_FOLDER = Path("analysis/results")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("GPS DRIFT ANOMALY ANALYSIS")
print("=" * 65)

# ==========================================
# 2. LOAD DATASET
# ==========================================

csv_files = list(DATASET_PATH.rglob(TARGET_FILE))

if not csv_files:
    raise FileNotFoundError(
        f"Dataset not found: {TARGET_FILE}"
    )

df = pd.read_csv(csv_files[0])

original_count = len(df)

print("\nDATASET LOADED SUCCESSFULLY")
print("Dataset:", csv_files[0])
print("Original records:", original_count)
print("Original columns:", len(df.columns))

# ==========================================
# 3. VALIDATE AND CLEAN DATA
# ==========================================

required = [
    "time", "gps_x", "gps_y", "gps_z",
    "real_lat", "real_long",
    "aim_lat", "aim_long", "aim_z"
]

for col in required:
    if col not in df.columns:
        raise ValueError(
            f"Missing required column: {col}"
        )

numeric_columns = [
    "time", "gps_x", "gps_y", "gps_z",
    "real_lat", "real_long",
    "aim_lat", "aim_long", "aim_z",
    "wind_speed", "wind_angle",
    "air_pressure", "battery_voltage",
    "battery_current", "battery_remain"
]

# Preserve original missing-value information
missing_values = df.isnull().sum()

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

df = df.dropna(
    subset=["time", "gps_x", "gps_y", "gps_z"]
)

df = df.sort_values("time").reset_index(drop=True)

print("\nDATA CLEANING")
print("Original records:", original_count)
print("Valid records:", len(df))
print("Removed records:", original_count - len(df))

if len(df) < 3:
    raise ValueError(
        "Not enough valid records for statistical analysis."
    )

# ==========================================
# 4. TARGET COORDINATE VALIDATION
# ==========================================

target_columns = [
    "aim_lat", "aim_long", "aim_z"
]

df["target_available"] = (
    df[target_columns].notna().all(axis=1)
    & (df[target_columns] != 0).all(axis=1)
)

target_available = int(
    df["target_available"].sum()
)

print("\nTARGET COORDINATE CHECK")
print("Available:", target_available)
print("Unavailable:", len(df) - target_available)

# ==========================================
# 5. GPS POSITION STATISTICS
# ==========================================

gps_columns = [
    "gps_x", "gps_y", "gps_z"
]

gps_statistics = df[gps_columns].describe()

print("\nGPS POSITION STATISTICS")
print(gps_statistics)

# ==========================================
# 6. POSITION CHANGE ANALYSIS
# ==========================================

df["delta_x"] = df["gps_x"].diff()
df["delta_y"] = df["gps_y"].diff()
df["delta_z"] = df["gps_z"].diff()

df["position_change"] = np.sqrt(
    df["delta_x"] ** 2
    + df["delta_y"] ** 2
    + df["delta_z"] ** 2
)

print("\nPOSITION CHANGE STATISTICS")
print(df["position_change"].describe())

# ==========================================
# 7. POSITION CHANGE RATE
# ==========================================

df["elapsed_time"] = df["time"].diff()

df["position_change_rate"] = (
    df["position_change"] /
    df["elapsed_time"].where(
        df["elapsed_time"] > 0
    )
)

print("\nPOSITION CHANGE RATE")
print(df["position_change_rate"].describe())

# Note:
# Rate units depend on the original dataset units.
# GPS coordinate units and time units must be verified.

# ==========================================
# 8. POTENTIAL ANOMALY DETECTION
# ==========================================

q1 = df["position_change"].quantile(0.25)
q3 = df["position_change"].quantile(0.75)

iqr = q3 - q1

lower_limit = q1 - (1.5 * iqr)
upper_limit = q3 + (1.5 * iqr)

df["potential_anomaly"] = (
    (df["position_change"] < lower_limit)
    | (df["position_change"] > upper_limit)
)

anomaly_count = int(
    df["potential_anomaly"].sum()
)

print("\nPOTENTIAL ANOMALY DETECTION")
print("Q1:", q1)
print("Q3:", q3)
print("IQR:", iqr)
print("Lower limit:", lower_limit)
print("Upper limit:", upper_limit)
print("Potential anomalies:", anomaly_count)

# These are statistical outliers, not confirmed GPS drift.

# ==========================================
# 9. COMPLETE STATISTICAL ANALYSIS
# ==========================================

statistics = {}

print("\nCOMPLETE STATISTICAL ANALYSIS")

for column in gps_columns + [
    "position_change",
    "position_change_rate"
]:

    values = df[column].dropna()

    if len(values) == 0:
        continue

    statistics[column] = {
        "count": values.count(),
        "mean": values.mean(),
        "median": values.median(),
        "std": values.std(),
        "variance": values.var(),
        "skewness": values.skew(),
        "minimum": values.min(),
        "maximum": values.max(),
        "range": values.max() - values.min(),
        "Q1": values.quantile(0.25),
        "Q3": values.quantile(0.75),
        "IQR": (
            values.quantile(0.75)
            - values.quantile(0.25)
        )
    }

    print(f"\n{column.upper()}")

    for name, value in statistics[column].items():
        print(f"{name}: {value:.6f}")

# ==========================================
# 10. CORRELATION ANALYSIS
# ==========================================

correlation_columns = [
    "gps_x",
    "gps_y",
    "gps_z",
    "wind_speed",
    "wind_angle",
    "air_pressure",
    "battery_voltage",
    "battery_current",
    "position_change",
    "position_change_rate"
]

available_columns = [
    col for col in correlation_columns
    if col in df.columns
]

correlation = df[available_columns].corr()

print("\nCORRELATION MATRIX")
print(correlation.round(3))

correlation.to_csv(
    OUTPUT_FOLDER / "gps_correlation_matrix.csv"
)

# Correlation describes association, not causation.

# ==========================================
# 11. WIND SPEED GROUP COMPARISON
# ==========================================

group_comparison = None
wind_median = None

if "wind_speed" in df.columns:

    wind_median = df["wind_speed"].median()

    df["wind_group"] = np.where(
        df["wind_speed"] <= wind_median,
        "Low Wind",
        "High Wind"
    )

    group_comparison = df.groupby(
        "wind_group"
    ).agg(
        record_count=("position_change_rate", "count"),
        mean_change=("position_change_rate", "mean"),
        median_change=("position_change_rate", "median"),
        std_change=("position_change_rate", "std"),
        mean_wind_speed=("wind_speed", "mean")
    )

    print("\nWIND SPEED GROUP COMPARISON")
    print("Wind speed median:", wind_median)
    print(group_comparison)

    group_comparison.to_csv(
        OUTPUT_FOLDER / "wind_group_comparison.csv"
    )

else:
    print("\nWind speed column unavailable.")
    df["wind_group"] = "Not available"

# ==========================================
# 12. EXPORT ANALYSIS RESULTS
# ==========================================

results_file = (
    OUTPUT_FOLDER / "gps_analysis_results.csv"
)

summary_file = (
    OUTPUT_FOLDER / "gps_analysis_summary.txt"
)

df.to_csv(results_file, index=False)

# ==========================================
# 13. GENERATE SUMMARY REPORT
# ==========================================

with open(
    summary_file, "w", encoding="utf-8"
) as file:

    file.write("GPS DRIFT ANOMALY ANALYSIS\n")
    file.write("=" * 60 + "\n")

    file.write(f"\nDataset: {TARGET_FILE}\n")
    file.write(f"Original records: {original_count}\n")
    file.write(f"Valid records: {len(df)}\n")
    file.write(
        f"Removed records: {original_count - len(df)}\n"
    )

    file.write("\nTARGET COORDINATE VALIDATION\n")
    file.write(
        f"Available: {target_available}\n"
    )
    file.write(
        f"Unavailable: {len(df) - target_available}\n"
    )

    file.write("\nGPS STATISTICS\n")
    file.write(gps_statistics.to_string())

    file.write("\n\nCOMPLETE STATISTICAL ANALYSIS\n")

    for column, values in statistics.items():

        file.write(f"\n{column.upper()}\n")

        for name, value in values.items():
            file.write(
                f"{name}: {value:.6f}\n"
            )

    file.write("\n\nPOSITION CHANGE OUTLIER ANALYSIS\n")
    file.write(f"Q1: {q1:.6f}\n")
    file.write(f"Q3: {q3:.6f}\n")
    file.write(f"IQR: {iqr:.6f}\n")
    file.write(f"Upper limit: {upper_limit:.6f}\n")
    file.write(
        f"Potential anomalies: {anomaly_count}\n"
    )

    file.write("\n\nCORRELATION MATRIX\n")
    file.write(correlation.round(4).to_string())

    if group_comparison is not None:
        file.write("\n\nWIND GROUP COMPARISON\n")
        file.write(group_comparison.to_string())

    file.write(
        "\n\nNOTE: Statistical outliers are not "
        "automatically confirmed GPS drift anomalies."
    )

# ==========================================
# 14. GRAPH 1 - GPS POSITION OVER TIME
# ==========================================

fig, axes = plt.subplots(
    3, 1, figsize=(12, 10)
)

for ax, column in zip(axes, gps_columns):

    ax.plot(
        df["time"],
        df[column],
        linewidth=1
    )

    ax.set_title(
        f"{column.upper()} OVER TIME"
    )

    ax.set_xlabel("Time")
    ax.set_ylabel("Recorded value")
    ax.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    OUTPUT_FOLDER / "gps_position_over_time.png",
    dpi=300
)

plt.close()

# ==========================================
# 15. GRAPH 2 - POSITION CHANGES
# ==========================================

plt.figure(figsize=(12, 6))

plt.plot(
    df["time"],
    df["position_change"],
    label="Position change",
    linewidth=1
)

plt.axhline(
    upper_limit,
    linestyle="--",
    label="Upper IQR threshold"
)

anomalies = df[df["potential_anomaly"]]

plt.scatter(
    anomalies["time"],
    anomalies["position_change"],
    label="Potential anomalies",
    s=25
)

plt.title("GPS POSITION CHANGES AND POTENTIAL ANOMALIES")
plt.xlabel("Time")
plt.ylabel("Position change (dataset units)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_FOLDER / "gps_position_changes.png",
    dpi=300
)

plt.close()

# ==========================================
# 16. GRAPH 3 - GEOGRAPHIC TRACK
# ==========================================

plt.figure(figsize=(9, 7))

plt.scatter(
    df["real_long"],
    df["real_lat"],
    c=df["time"],
    s=12
)

plt.colorbar(label="Time")

plt.title("RECORDED GEOGRAPHIC TRAJECTORY")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_FOLDER / "gps_geographic_track.png",
    dpi=300
)

plt.close()

# ==========================================
# 17. GRAPH 4 - WIND GROUP COMPARISON
# ==========================================

if group_comparison is not None:

    plt.figure(figsize=(9, 6))

    group_comparison["mean_change"].plot(
        kind="bar",
        rot=0
    )

    plt.title(
        "POSITION CHANGE RATE: LOW WIND VS HIGH WIND"
    )

    plt.xlabel("Wind speed group")
    plt.ylabel("Mean position change rate")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_FOLDER / "wind_group_comparison.png",
        dpi=300
    )

    plt.close()

# ==========================================
# 18. COMPLETION
# ==========================================

print("\n" + "=" * 65)
print("GPS ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 65)

print("\nGENERATED FILES:")

output_files = [
    "gps_analysis_results.csv",
    "gps_analysis_summary.txt",
    "gps_correlation_matrix.csv",
    "gps_position_over_time.png",
    "gps_position_changes.png",
    "gps_geographic_track.png"
]

if group_comparison is not None:
    output_files.extend([
        "wind_group_comparison.csv",
        "wind_group_comparison.png"
    ])

for index, filename in enumerate(output_files, 1):
    print(f"{index}. {filename}")

print("\nTotal valid records:", len(df))
print("Potential anomalies:", anomaly_count)
print("Output folder:", OUTPUT_FOLDER)

print("\n" + "=" * 65)
