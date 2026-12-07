import numpy as np
import pandas as pd
from src.Constants import *
from src.prediction.MatchupPrediction import predict_zone
from src.prediction.PitcherHistory import build_evaluation_pitcher_history

"""
This module provides a function to run test data evaluation for hitter predictions. It loads the historical data, builds the pitcher profiles, and evaluates the predictions against the holdout data. It calculates the mean absolute error (MAE) for different prediction schemes and prints the results.
Functions: main()
"""

"""
Run test data evaluation for hitter predictions.
This function loads the historical data, builds the pitcher profiles, and evaluates the predictions against the holdout data. It calculates the mean absolute error (MAE) for different prediction schemes and prints the results.
"""
def main():
    splits = CSV_FOLDER / "splits"
    history = pd.read_csv(splits / "hitters_training.csv")
    holdout = pd.read_csv(splits / "hitters_test.csv")
    target = "estimated_slg_using_speedangle"
    start, end = map(pd.Timestamp, WINDOWS["test"])
    dates = pd.to_datetime(holdout["game_date"])
    pitch_id = ["game_pk", "at_bat_number", "pitch_number"]
    if holdout.empty or not dates.between(start, end, inclusive="left").all():
        raise ValueError("Expected pitches from the September holdout window.")
    if holdout.duplicated(pitch_id).any() or not np.isfinite(holdout[target]).all():
        raise ValueError("Holdout contains duplicate pitches or invalid xSLG values.")
    profiles, deviations = build_evaluation_pitcher_history()
    combination = {
        "release_speed": RELEASE_SPEED_WEIGHT,
        "release_pos_x": RELEASE_POS_X_WEIGHT,
        "release_pos_z": RELEASE_POS_Z_WEIGHT,
        "pfx_x": MOVEMENT_X_WEIGHT,
        "pfx_z": MOVEMENT_Z_WEIGHT,
        "effective_speed": EFFECTIVE_SPEED_WEIGHT,
        "release_spin_rate": SPIN_RATE_WEIGHT,
        "release_extension": RELEASE_EXTENSION_WEIGHT,
    }
    schemes = {
        "combination": combination,
        "equal": dict.fromkeys(combination, 1 / len(combination)),
    }
    # Build the baselines and index historical cases by hitter and zone.
    zone_keys = ["player_id", "zone"]
    mean_name = "hitter-zone, pitch-type, and handedness mean"
    means = history.groupby(zone_keys + ["pitch_type", "p_throws"])[target].mean()
    complete = np.isfinite(history[[*combination, target]]).all(axis=1)
    valid = complete & history["pitch_type"].notna() & history["p_throws"].isin(["L", "R"])
    cases_by_zone = {}
    for key, rows in history.loc[valid].groupby(zone_keys):
        cases_by_zone[key] = list(rows.itertuples(index=False))
    predictions = pd.DataFrame(index=holdout.index, columns=[*schemes, mean_name], dtype=float)
    missing_profiles = 0
    for index, pitch in enumerate(holdout.itertuples(index=False)):
        key = (pitch.player_id, pitch.zone)
        predictions.at[index, mean_name] = means.get((*key, pitch.pitch_type, pitch.p_throws), np.nan)
        profile = profiles.get((pitch.pitcher, pitch.pitch_type))
        if profile is None:
            missing_profiles += 1
            continue
        for name, weights in schemes.items():
            prediction, _ = predict_zone(profile, cases_by_zone.get(key, []), weights, deviations, target)
            predictions.at[index, name] = prediction
    errors = predictions.sub(holdout[target], axis=0).abs()
    paired = errors.dropna()
    print(f"September pitches: {len(holdout):,}")
    print(f"Pitches without a pitcher profile: {missing_profiles:,}")
    print(f"Pitches predicted by all methods: {len(paired):,}")
    for name in errors:
        count = errors[name].count()
        print(f"{name}: {count:,} predictions ({count / len(holdout):.1%}), MAE {errors[name].mean():.4f}, paired MAE {paired[name].mean():.4f}")

if __name__ == "__main__":
    main()
