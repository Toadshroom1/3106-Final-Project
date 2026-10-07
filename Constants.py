from pathlib import Path

CSV_FOLDER = Path(__file__).resolve().parent / "csv files"
CSV_FOLDER.mkdir(exist_ok=True)

fastball_types = ['FF', 'FC', 'SI']
breaking_types = ['SL', 'CU', 'KC', 'SC', 'SV', 'ST']
off_speed_types = ['CH', 'FO', 'FS', 'KN', 'EP']
SAME_PITCH_TYPE_WEIGHT = 0.95
ACCEPTABLE_RANGE_MULTIPLIER = 1.5
RELEASE_SPEED_WEIGHT = 0.125
RELEASE_POS_X_WEIGHT = 0.125
RELEASE_POS_Z_WEIGHT = 0.125
MOVEMENT_X_WEIGHT = 0.125
MOVEMENT_Z_WEIGHT = 0.125
EFFECTIVE_SPEED_WEIGHT = 0.125
SPIN_RATE_WEIGHT = 0.125
RELEASE_EXTENSION_WEIGHT = 0.125
