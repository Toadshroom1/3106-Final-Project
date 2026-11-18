import csv
from datetime import date
from pathlib import Path
from Constants import CSV_FOLDER


"""
This module provides a function to split training data for pitchers and hitters into separate CSV files based on predefined date ranges. The training data is read from existing CSV files, and the rows are assigned to different splits (history, validation, test) based on their game dates. The resulting split data is saved to new CSV files in a specified output directory.
Functions:
- SplitTrainingData: Split the training data for pitchers and hitters into separate CSV files based on predefined date ranges
"""
WINDOWS = {
    "training": (date(2026, 4, 1), date(2026, 7, 1)),
    "validation": (date(2026, 7, 1), date(2026, 9, 1)),
    "test": (date(2026, 9, 1), date(2026, 10, 1)),
}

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

if __name__ == "__main__":
    SplitTrainingData()
