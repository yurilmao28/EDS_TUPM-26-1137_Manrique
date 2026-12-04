
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go


# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

PROJECT_ROOT = Path.cwd()

DATASET_PATH = (
    PROJECT_ROOT
    / "dataset"
    / "AMOVFLY-Dataset-main"
    / "FAVS"
    / "FAVS"
    / "UavY_P200A20VarS4_2.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "analysis" / "results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD AND PREPARE DATA
# --------------------------------------------------

print("Loading AMOVFLY dataset...")

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found:\n{DATASET_PATH}\n"
        "Check the dataset folder location."
    )

df = pd.read_csv(DATASET_PATH)

required_columns = [
    "time",
    "gps_x",
    "gps_y",
    "gps_z",
    "real_lat",
    "real_long",
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# Convert required columns to numeric.
for column in required_columns:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    )

# Keep valid GPS records.
df = df.dropna(
    subset=["time", "gps_x", "gps_y", "gps_z"]
).sort_values("time").reset_index(drop=True)

# Keep records with valid geographic coordinates.
geo_df = df.dropna(
    subset=["real_lat", "real_long"]
).copy()

if len(geo_df) < 2:
    raise ValueError(
        "Not enough valid geographic records "
        "for the trajectory animation."
    )

# Calculate consecutive 3D position changes.
df["position_change"] = (
    df["gps_x"].diff() ** 2
    + df["gps_y"].diff() ** 2
    + df["gps_z"].diff() ** 2
) ** 0.5

change_df = df.dropna(
    subset=["position_change"]
).copy()

if change_df.empty:
    raise ValueError(
        "Not enough records to calculate position changes."
    )

# Identify potential anomalies using the IQR method.
q1 = change_df["position_change"].quantile(0.25)
q3 = change_df["position_change"].quantile(0.75)
iqr = q3 - q1

upper_limit = q3 + (1.5 * iqr)

change_df["potential_anomaly"] = (
    change_df["position_change"] > upper_limit
)

print(f"Valid GPS records: {len(df)}")
print(f"Valid geographic records: {len(geo_df)}")
print(
    "Potential anomalies:",
    int(change_df["potential_anomaly"].sum())
)


# --------------------------------------------------
# 3. FRAME SELECTION
# --------------------------------------------------

def create_frame_indices(data_length, max_frames=120):
    """Select evenly spaced animation frames."""

    if data_length <= max_frames:
        return list(range(1, data_length + 1))

    indices = [
        round(i * (data_length - 1) / (max_frames - 1)) + 1
        for i in range(max_frames)
    ]

    return sorted(set(indices))


# --------------------------------------------------
# 4. GPS TRAJECTORY ANIMATION
# --------------------------------------------------

print("\nCreating GPS trajectory animation...")

trajectory_frames = []
trajectory_indices = create_frame_indices(len(geo_df))

for frame_number, end_index in enumerate(trajectory_indices):

    current_data = geo_df.iloc[:end_index]

    trajectory_frames.append(
        go.Frame(
            name=str(frame_number),
            data=[
                go.Scattergeo(
                    lon=current_data["real_long"],
                    lat=current_data["real_lat"],
                    mode="lines",
                    line=dict(width=3),
                    name="GPS Trajectory",
                ),
                go.Scattergeo(
                    lon=[
                        current_data["real_long"].iloc[-1]
                    ],
                    lat=[
                        current_data["real_lat"].iloc[-1]
                    ],
                    mode="markers",
                    marker=dict(size=9),
                    name="Current Position",
                ),
            ],
            traces=[0, 1],
        )
    )

initial_data = geo_df.iloc[:1]

trajectory_fig = go.Figure(
    data=[
        go.Scattergeo(
            lon=initial_data["real_long"],
            lat=initial_data["real_lat"],
            mode="lines",
            line=dict(width=3),
            name="GPS Trajectory",
        ),
        go.Scattergeo(
            lon=initial_data["real_long"],
            lat=initial_data["real_lat"],
            mode="markers",
            marker=dict(size=9),
            name="Current Position",
        ),
    ],
    frames=trajectory_frames,
)

trajectory_fig.update_layout(
    title="GPS Trajectory Animation",
    geo=dict(
        projection_type="natural earth",
        showland=True,
        showcountries=True,
    ),
    height=650,
    margin=dict(l=20, r=20, t=70, b=80),
    updatemenus=[
        {
            "type": "buttons",
            "direction": "left",
            "x": 0.1,
            "y": 0,
            "showactive": False,
            "buttons": [
                {
                    "label": "Play",
                    "method": "animate",
                    "args": [
                        None,
                        {
                            "frame": {
                                "duration": 80,
                                "redraw": True,
                            },
                            "fromcurrent": True,
                            "transition": {"duration": 0},
                        },
                    ],
                },
                {
                    "label": "Pause",
                    "method": "animate",
                    "args": [
                        [None],
                        {
                            "frame": {
                                "duration": 0,
                                "redraw": False,
                            },
                            "mode": "immediate",
                            "transition": {"duration": 0},
                        },
                    ],
                },
            ],
        }
    ],
    sliders=[
        {
            "active": 0,
            "x": 0.1,
            "y": -0.08,
            "len": 0.85,
            "steps": [
                {
                    "method": "animate",
                    "label": str(i + 1),
                    "args": [
                        [str(i)],
                        {
                            "mode": "immediate",
                            "frame": {
                                "duration": 0,
                                "redraw": True,
                            },
                            "transition": {"duration": 0},
                        },
                    ],
                }
                for i in range(len(trajectory_frames))
            ],
        }
    ],
)

trajectory_path = (
    OUTPUT_DIR / "gps_trajectory_animation.html"
)

trajectory_fig.write_html(
    str(trajectory_path),
    include_plotlyjs=True,
)

print("GPS trajectory animation saved.")


# --------------------------------------------------
# 5. POSITION CHANGE AND ANOMALY ANIMATION
# --------------------------------------------------

print("\nCreating position change animation...")

change_frames = []
change_indices = create_frame_indices(len(change_df))

for frame_number, end_index in enumerate(change_indices):

    current_data = change_df.iloc[:end_index]

    anomaly_data = current_data[
        current_data["potential_anomaly"]
    ]

    change_frames.append(
        go.Frame(
            name=str(frame_number),
            data=[
                go.Scatter(
                    x=current_data["time"],
                    y=current_data["position_change"],
                    mode="lines",
                    name="Position Change",
                    line=dict(width=2),
                ),
                go.Scatter(
                    x=anomaly_data["time"],
                    y=anomaly_data["position_change"],
                    mode="markers",
                    name="Potential Anomalies",
                    marker=dict(
                        size=9,
                        symbol="x",
                    ),
                ),
            ],
            traces=[0, 1],
        )
    )

initial_change = change_df.iloc[:1]

change_fig = go.Figure(
    data=[
        go.Scatter(
            x=initial_change["time"],
            y=initial_change["position_change"],
            mode="lines",
            name="Position Change",
            line=dict(width=2),
        ),
        go.Scatter(
            x=[],
            y=[],
            mode="markers",
            name="Potential Anomalies",
            marker=dict(
                size=9,
                symbol="x",
            ),
        ),
    ],
    frames=change_frames,
)

change_fig.add_hline(
    y=upper_limit,
    line_dash="dash",
    annotation_text="IQR Upper Limit",
)

change_fig.update_layout(
    title="GPS Position Change and Potential Anomalies",
    xaxis_title="Time",
    yaxis_title="3D Position Change (coordinate units)",
    height=600,
    hovermode="x unified",
    margin=dict(l=60, r=30, t=80, b=100),
    updatemenus=[
        {
            "type": "buttons",
            "direction": "left",
            "x": 0.1,
            "y": 0,
            "showactive": False,
            "buttons": [
                {
                    "label": "Play",
                    "method": "animate",
                    "args": [
                        None,
                        {
                            "frame": {
                                "duration": 80,
                                "redraw": True,
                            },
                            "fromcurrent": True,
                            "transition": {"duration": 0},
                        },
                    ],
                },
                {
                    "label": "Pause",
                    "method": "animate",
                    "args": [
                        [None],
                        {
                            "frame": {
                                "duration": 0,
                                "redraw": False,
                            },
                            "mode": "immediate",
                            "transition": {"duration": 0},
                        },
                    ],
                },
            ],
        }
    ],
    sliders=[
        {
            "active": 0,
            "x": 0.1,
            "y": -0.12,
            "len": 0.85,
            "steps": [
                {
                    "method": "animate",
                    "label": str(i + 1),
                    "args": [
                        [str(i)],
                        {
                            "mode": "immediate",
                            "frame": {
                                "duration": 0,
                                "redraw": True,
                            },
                            "transition": {"duration": 0},
                        },
                    ],
                }
                for i in range(len(change_frames))
            ],
        }
    ],
)

change_path = (
    OUTPUT_DIR / "position_change_animation.html"
)

change_fig.write_html(
    str(change_path),
    include_plotlyjs=True,
)

print("Position change animation saved.")


# --------------------------------------------------
# 6. COMPLETION
# --------------------------------------------------

print("\n======================================")
print("ANIMATIONS COMPLETED SUCCESSFULLY!")
print("======================================")

print("\nGenerated files:")
print(trajectory_path)
print(change_path)

print("\nBoth animations include Play and Pause controls.")
