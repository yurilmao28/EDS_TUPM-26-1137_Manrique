# Statistical Analysis and Visualization of UAV Flight Position Variations Using Python

**Topic ID:** AUT-03 – Autonomous Systems and Robotics  
**Concept:** 03 – GPS Drift Anomalies  
**Course:** Engineering Data Analytics  
**Student:** Yuri Seandrei Manrique  
**Section:** BSECE 1-C  
**Year Level:** First Year College  
**Department:** Electronics Engineering  
**Institution:** Technological University of the Philippines – Manila

---

## 1. Project Overview

This project focuses on the statistical analysis and visualization of flight position variations in Unmanned Aerial Vehicle (UAV) systems using Python. It uses the AMOVFLY Dataset to examine UAV flight records, calculate statistical measurements, identify potential anomalies, and visualize position changes and flight trajectories.

The project also includes a Flask-based web application that allows users to register, sign in, access a protected dashboard, and view the generated statistical results, graphs, and interactive animations.

## 2. Project Objectives

- Analyze UAV flight position data using Python.
- Perform data loading, filtering, and cleaning.
- Calculate descriptive statistical measurements.
- Identify potential statistical anomalies using the Interquartile Range (IQR) method.
- Visualize UAV flight position variations and trajectories.
- Examine relationships between selected flight parameters.
- Develop a Flask web application for presenting the analysis results.

## 3. Dataset Information

**Dataset Name:** AMOVFLY Dataset

**Dataset Repository:**  
https://github.com/YujiaoHu/AMOVFLY-Dataset

The project uses the following CSV file:

`UavY_P200A20VarS4_2.csv`

**Selected Variables:**

| Variable | Description |
|---|---|
| `gps_x` | UAV X position |
| `gps_y` | UAV Y position |
| `gps_z` | UAV altitude/vertical position |
| `real_lat` | Recorded latitude |
| `real_long` | Recorded longitude |
| `aim_lat` | Reference latitude |
| `aim_long` | Reference longitude |
| `wind_speed` | Wind speed |
| `wind_angle` | Wind direction angle |
| `air_pressure` | Air pressure |
| `battery_current` | Battery current |

**Dataset Filtering:**

The selected flight record is `UavY_P200A20VarS4_2.csv`, located in the FAVS dataset directory. The analysis checks the availability of required values and uses valid records for statistical computation.

**Dataset License:**

Refer to the original AMOVFLY repository for its license and redistribution conditions:

https://github.com/YujiaoHu/AMOVFLY-Dataset

The original dataset must only be redistributed when permitted by its license. If redistribution is not permitted, users must obtain it from the original source.

## 4. System Features

### Features Retained from Activity 10

The application continues the Flask foundation developed in Activity 10, including:

- Flask application initialization and routing.
- User registration and authentication.
- Password hashing and validation.
- SQLite database integration.
- Protected pages for authenticated users.
- HTML templates and CSS styling.

### New Features

- UAV flight dataset analysis using Python.
- Statistical computation and summary generation.
- Potential anomaly identification using IQR.
- Correlation analysis of selected variables.
- Wind-condition comparison.
- Four static data visualizations.
- Two interactive data animations with playback controls.
- Web-based dashboard for presenting analytical results.

## 5. Technologies and Dependencies

The project uses the following technologies:

- **Python** – Main programming language.
- **Flask** – Web application framework.
- **Pandas** – Dataset processing and statistical analysis.
- **NumPy** – Numerical computations.
- **Matplotlib** – Static data visualization.
- **Plotly** – Interactive data animations.
- **HTML and CSS** – Web interface development.
- **SQLite** – User account database.
- **Werkzeug** – Password hashing and security utilities.

## 6. Project Structure

```text
EDS_TUPM-26-1137_Manrique/
│
├── app.py
├── models.py
├── forms.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── analysis/
│   ├── gps_analysis.py
│   ├── gps_animations.py
│   └── results/
│
├── dataset/
│   └── AMOVFLY-Dataset-main/
│
├── static/
│   ├── css/
│   ├── graphs/
│   └── animations/
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── signup.html
│   ├── signin.html
│   ├── dashboard.html
│   ├── analysis.html
│   └── about.html
│
├── instance/
│
└── outputs/
    ├── static/
    ├── animations/
    └── tables/
```

*Note: The directory structure above describes the intended submission organization. Adjust it to match the actual files in the repository.*

## 7. Installation and Setup

### Prerequisites

- Python 3.10 or later, compatible with the project's dependencies.
- Git.
- A web browser.
- Visual Studio Code or another Python development environment.

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/EDS_TUPM-26-1137_Manrique.git
```

### Step 2: Navigate to the Project Directory

```bash
cd EDS_TUPM-26-1137_Manrique
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure the Secret Key

Set a secure Flask secret key through an environment variable before launching the application.

For Windows PowerShell:

```powershell
$env:SECRET_KEY = "replace-with-your-own-secret-key"
```

Do not publish your actual secret key in the repository.

### Step 7: Initialize the Database

The application should initialize its SQLite database and required account tables when configured to do so. Ensure the `instance/` directory exists and is writable.

### Step 8: Run the Application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## 8. User Registration and Authentication

1. Open the application in your browser.
2. Navigate to the Sign Up page.
3. Enter the required account information.
4. Register a new account.
5. Sign in using the registered credentials.
6. Access the protected dashboard.
7. Navigate to the analysis page to view the generated results.
8. Sign out when finished.

## 9. Regenerating the Analysis

The analysis scripts are located in the `analysis/` directory.

To regenerate the statistical results, execute:

```bash
python analysis/gps_analysis.py
```

To regenerate the interactive animations, execute:

```bash
python analysis/gps_animations.py
```

Ensure that the dataset is available at the expected path before running either script.

The generated results include statistical summaries, CSV tables, static graphs, and interactive animation files.

## 10. Visualizations and Playback

The project includes four static visualizations:

1. **GPS Position Over Time** – Presents the changes in the UAV's X, Y, and Z position coordinates throughout the flight.
2. **GPS Position Changes and Potential Anomalies** – Displays consecutive position changes and highlights potential statistical outliers identified using the IQR method.
3. **GPS Geographic Track** – Shows the recorded geographic flight trajectory using latitude and longitude.
4. **Wind Group Comparison** – Compares position-change rates between high-wind and low-wind groups.

The project also includes two interactive animations:

- UAV geographic trajectory animation.
- Position-change animation with potential anomaly markers.

Users can access the visualizations through the protected analysis page. The animations provide Play and Pause controls for examining the data over time.

## 11. Statistical Analysis Methods

The project applies the following methods:

- Descriptive statistics, including mean, median, variance, standard deviation, minimum, and maximum.
- Interquartile Range (IQR) for identifying potential statistical outliers.
- Correlation analysis for examining relationships between selected variables.
- Comparative analysis of position-change rates under different wind conditions.
- Data visualization for presenting flight position patterns.

Statistical outliers are treated as potential anomalies and are not automatically considered confirmed GPS errors.

## 12. Known Limitations

- The analysis is based on a selected UAV flight record rather than every flight in the complete dataset.
- Statistical outliers do not necessarily represent actual GPS drift.
- Correlation results indicate relationships and do not establish causation.
- Wind-condition comparisons are exploratory.
- Interpretation of coordinate measurements depends on the dataset's coordinate definitions and units.
- Interactive animations depend on the availability of their exported HTML files.
- Local execution requires the correct dataset location and installed dependencies.

## 13. References

1. AMOVFLY Dataset. GitHub repository. https://github.com/YujiaoHu/AMOVFLY-Dataset
2. Python Software Foundation. Python Documentation. https://docs.python.org/3/
3. Pallets Projects. Flask Documentation. https://flask.palletsprojects.com/
4. Pandas Development Team. Pandas Documentation. https://pandas.pydata.org/docs/
5. NumPy Developers. NumPy Documentation. https://numpy.org/doc/
6. Matplotlib Development Team. Matplotlib Documentation. https://matplotlib.org/stable/
7. Plotly Technologies Inc. Plotly Python Documentation. https://plotly.com/python/

---

## 14. Author

**Yuri Seandrei Manrique**  
Bachelor of Science in Electronics Engineering  
BSECE 1-C  
Technological University of the Philippines – Manila

**Project:** Engineering Data Analytics  
**Topic:** AUT-03 – Autonomous Systems and Robotics  
**Concept:** GPS Drift Anomalies
