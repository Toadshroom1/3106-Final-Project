import csv
from calendar import monthrange
from datetime import date, timedelta
import pandas as pd
from CleanData import removeRowsWithoutEvents, setMissingExpectedSlugToZero
from Constants import CSV_FOLDER, PREVIOUS_SEASON_END, PREVIOUS_SEASON_START, WINDOWS
from RetreiveStatcastData import getStatcastData


"""
This module provides a function to split training data for pitchers and hitters into separate CSV files based on predefined date ranges. The training data is read from existing CSV files, and the rows are assigned to different splits (history, validation, test) based on their game dates. The resulting split data is saved to new CSV files in a specified output directory.
Functions:
- SplitTrainingData: Split the training data for pitchers and hitters into separate CSV files based on predefined date ranges
"""

"""
This function splits the training data for pitchers and hitters into separate CSV files based on predefined date ranges. It reads the training data from existing CSV files, assigns rows to different splits (history, validation, test) based on their game dates, and saves the resulting split data to new CSV files in a specified output directory.
Inputs: None
Outputs: CSV files containing the split training data for pitchers and hitters
"""
def SplitTrainingData():
    output_dir = CSV_FOLDER / "splits"
    for role in ("hitters", "pitchers"):
        source_path = CSV_FOLDER / f"training_{role}.csv"
        splits = {name: [] for name in WINDOWS}
        # Keep all columns and assign rows using their game dates.
        with source_path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            columns = reader.fieldnames
            if not columns or "game_date" not in columns:
                raise ValueError(f"{source_path.name} is missing game_date.")
            for row in reader:
                game_date = date.fromisoformat(row["game_date"])
                for name, (start, end) in WINDOWS.items():
                    if start <= game_date < end:
                        splits[name].append(row)
                        break
                else:
                    raise ValueError(f"{source_path.name}: unexpected date {game_date}")
        output_dir.mkdir(exist_ok=True)
        for name, rows in splits.items():
            output_path = output_dir / f"{role}_{name}.csv"
            with output_path.open("w", encoding="utf-8", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=columns)
                writer.writeheader()
                writer.writerows(rows)
            print(f"{output_path.name}: {len(rows):,} rows")
    build_opponent_pitcher_history(output_dir)

"""
This function builds a history of pitches thrown by opposing pitchers for hitters in the validation and test splits. It retrieves the relevant pitch data from Statcast, filters it based on the opposing pitcher IDs found in the hitter splits, and saves the resulting history to a CSV file. The function also counts and reports the number of matches between the historical pitch data and the hitter splits.
Inputs:
- splits_dir: Path to the directory containing the hitter splits and where the opponent pitcher history will be saved
Outputs:
- CSV file containing the history of pitches thrown by opposing pitchers for hitters in the validation and test splits
"""
def build_opponent_pitcher_history(splits_dir):
    hitter_splits = {}
    opponents = set()
    # Load the hitter splits and collect their opposing pitcher IDs.
    for name in ("validation", "test"):
        rows = pd.read_csv(splits_dir / f"hitters_{name}.csv")
        hitter_splits[name] = rows
        for pitcher in rows["pitcher"].dropna():
            opponents.add(pitcher)
    if not opponents:
        raise ValueError("No opposing pitcher IDs found in the hitter splits.")
    columns = pd.read_csv(splits_dir / "pitchers_training.csv", nrows=0).columns.tolist()
    start, end = WINDOWS["training"]
    # Statcast includes the end date, while the split window excludes it.
    pitches = getStatcastData(str(start), str(end - timedelta(days=1)))
    history = pitches.loc[pitches["pitcher"].isin(opponents)].rename(columns={"pitcher": "player_id"})
    history = history[columns].sort_values(["player_id", "game_date"], kind="stable")
    if history.empty or not history["game_date"].between(str(start), str(end), inclusive="left").all():
        raise ValueError("Expected opponent pitches within the historical window.")
    hitter_path = splits_dir / "hitters_training.csv"
    hitter_history = pd.read_csv(hitter_path)
    hitter_ids = set(hitter_history["player_id"])
    for rows in hitter_splits.values():
        hitter_ids.update(rows["player_id"])
    hitter_frames = [hitter_history]
    pitcher_frames = [history]
    # Download one month at a time and keep only regular-season games.
    for month in range(PREVIOUS_SEASON_START.month, PREVIOUS_SEASON_END.month + 1):
        month_start = max(PREVIOUS_SEASON_START, date(2025, month, 1))
        month_end = min(PREVIOUS_SEASON_END, date(2025, month, monthrange(2025, month)[1]))
        season_pitches = getStatcastData(str(month_start), str(month_end))
        regular = season_pitches.loc[season_pitches["game_type"].eq("R")]
        if regular.empty or not regular["game_date"].between(str(month_start), str(month_end)).all():
            raise ValueError(f"Unexpected regular-season data for {month_start:%Y-%m}.")
        hitters = regular.loc[regular["batter"].isin(hitter_ids)].rename(columns={"batter": "player_id"})
        hitters = removeRowsWithoutEvents(hitters[hitter_history.columns]).copy()
        hitter_frames.append(setMissingExpectedSlugToZero(hitters))
        pitchers = regular.loc[regular["pitcher"].isin(opponents)].rename(columns={"pitcher": "player_id"})
        pitcher_frames.append(pitchers[columns])
        print(f"Loaded 2025 regular-season history for {month_start:%B}.")
    extended_hitters = pd.concat(hitter_frames, ignore_index=True)
    pitch_id = ["game_pk", "at_bat_number", "pitch_number"]
    if extended_hitters.duplicated(pitch_id).any():
        raise ValueError("Duplicate pitches in the extended hitter history.")
    history = pd.concat(pitcher_frames, ignore_index=True)
    temporary_hitters = hitter_path.with_suffix(".csv.tmp")
    extended_hitters.to_csv(temporary_hitters, index=False)
    temporary_hitters.replace(hitter_path)
    # Count matches only when the historical pitch has all scoring inputs.
    required_columns = []
    for column in columns:
        if column != "game_date":
            required_columns.append(column)
    usable = history.dropna(subset=required_columns)
    profile_keys = set(zip(usable["player_id"], usable["pitch_type"]))
    output = splits_dir / "opponent_pitchers_training.csv"
    temporary_output = output.with_suffix(".csv.tmp")
    history.to_csv(temporary_output, index=False)
    temporary_output.replace(output)
    print(f"Saved {len(history):,} pitches for {history['player_id'].nunique()} of {len(opponents)} opponents.")
    for name, rows in hitter_splits.items():
        matches = 0
        for pitcher, pitch_type in zip(rows["pitcher"], rows["pitch_type"]):
            if (pitcher, pitch_type) in profile_keys:
                matches += 1
        rate = matches / len(rows) if len(rows) else 0
        print(f"{name}: {matches:,}/{len(rows):,} matched ({rate:.1%})")

if __name__ == "__main__":
    SplitTrainingData()
    build_opponent_pitcher_history(CSV_FOLDER / "splits")
