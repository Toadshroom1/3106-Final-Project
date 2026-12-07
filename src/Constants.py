from datetime import date
from pathlib import Path

# Keep the datasets at the repository root.
CSV_FOLDER = Path(__file__).resolve().parents[1] / "csv files"
CSV_FOLDER.mkdir(exist_ok=True)

# The split windows include the start date and exclude the end date.
WINDOWS = {
    "training": (date(2026, 4, 1), date(2026, 7, 1)),
    "validation": (date(2026, 7, 1), date(2026, 9, 1)),
    "test": (date(2026, 9, 1), date(2026, 10, 1)),
}

PREVIOUS_SEASON_START = date(2025, 3, 18)
PREVIOUS_SEASON_END = date(2025, 9, 28)

fastball_types = ['FF', 'FC', 'SI']
breaking_types = ['SL', 'CU', 'KC', 'SC', 'SV', 'ST']
off_speed_types = ['CH', 'FO', 'FS', 'KN', 'EP']
SAME_PITCH_TYPE_WEIGHT = 0.95
ACCEPTABLE_RANGE_MULTIPLIER = 1.5
RELEASE_SPEED_WEIGHT = 0.025
RELEASE_POS_X_WEIGHT = 0.30
RELEASE_POS_Z_WEIGHT = 0.30
MOVEMENT_X_WEIGHT = 0.10
MOVEMENT_Z_WEIGHT = 0.10
EFFECTIVE_SPEED_WEIGHT = 0.025
SPIN_RATE_WEIGHT = 0.125
RELEASE_EXTENSION_WEIGHT = 0.025
