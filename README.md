# 3106-Final-Project

This project predicts a hitter's expected slugging (xSLG) by pitch location against a selected pitcher. It compares the pitcher's historical pitch profiles with the hitter's earlier pitches and uses a similarity-weighted mean of the matched pitches.

## Setup

From the project folder in PowerShell, create a virtual environment and install the dependencies. The project was run with Python 3.14.7.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "pybaseball>=2.2.7" "matplotlib>=3.11.2" "streamlit>=1.63.0"
```

The app and evaluation use the CSVs in `csv files/splits`.

## Run the matchup predictor

```powershell
.\.venv\Scripts\python.exe -m streamlit run src/app/streamlit_app.py
```

### Choose a matchup

- **Use local players.** Select a **Hitter ID** and **Pitcher ID** from the saved historical data.
- **Search Statcast by name.** Enter the first and last names of both players, then click **Search Statcast**. The app downloads their pitch history for the configured 2025 season dates and April–June 2026. This option needs an internet connection and still uses the local historical CSVs to build the feature scales for scoring. Click **Use local players** to return to the ID selectors.

Select an available **Pitch type** and click **Predict matchup**. A specific pitch type uses one pitcher profile. **All pitch types** compares each of the hitter's historical pitches with every available profile and uses its highest similarity score, so each historical pitch counts at most once per zone.

### How the prediction works

The app builds a representative profile for each pitch type by giving more recent pitches more weight when averaging the pitcher's history. For each zone, it compares those profiles with pitches the hitter previously faced in that zone. Similarity uses pitcher handedness, pitch type, and eight numeric features covering speed, movement, release position, spin rate, and release extension. The predicted xSLG is the weighted mean of the matched pitches' historical Statcast xSLG values, with more similar pitches contributing more.

### Read the heatmap

The center grid shows the nine zones over the plate. Four outer regions show pitches outside that grid. Each region displays predicted xSLG to three decimal places and the number of historical pitches with positive similarity. Blue marks lower predicted xSLG, red marks higher predicted xSLG, and gray with a dash marks a zone with zero matches. Use the match count to see how much historical data contributed to each estimate.

## Run the September holdout evaluation

```powershell
.\.venv\Scripts\python.exe -m src.evaluation.RunTestData
```

The program uses the 2025 regular season and April–June 2026 as history. July–August 2026 was used for validation, and September 2026 was held out for testing. The script compares the frozen combination weights with equal weights and a historical mean grouped by hitter, zone, pitch type, and pitcher handedness. It prints coverage and MAE for each method, along with paired MAE on the pitches predicted by all three.

## Validation and data preparation

Run the weight and range sweep on the existing validation split:

```powershell
.\.venv\Scripts\python.exe -m src.evaluation.TestWeights
```

To regenerate the data splits and rebuild the opponent history from Statcast:

```powershell
.\.venv\Scripts\python.exe -m src.data.SplitTrainingData
```
