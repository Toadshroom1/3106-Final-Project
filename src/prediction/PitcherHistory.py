import numpy as np
import pandas as pd
from src.data.CleanData import createWeightedAveragePitches
from src.Constants import CSV_FOLDER, PREVIOUS_SEASON_END, PREVIOUS_SEASON_START, WINDOWS
from src.data.StandardDeviation import calculateStandardDeviation

"""
This module provides a function to build evaluation pitcher history by loading historical data, calculating standard deviations for features, and creating weighted average pitches for each pitcher. It returns a dictionary of pitcher profiles and standard deviations for each pitch type and handedness.
Functions: build_evaluation_pitcher_history()
"""

"""
This function builds evaluation pitcher history by loading historical data, calculating standard deviations for features, and creating weighted average pitches for each pitcher. It returns a dictionary of pitcher profiles and standard deviations for each pitch type and handedness.
Inputs: None
Outputs: A tuple containing the pitcher profiles and standard deviations
"""
def build_evaluation_pitcher_history():
    history_path = CSV_FOLDER / "splits" / "opponent_pitchers_training.csv"
    history = pd.read_csv(history_path)
    features = ["release_speed", "release_pos_x", "release_pos_z", "pfx_x", "pfx_z", "effective_speed", "release_spin_rate", "release_extension"]
    # Check the date window before building any evaluation inputs.
    dates = pd.to_datetime(history["game_date"], errors="raise")
    start, end = WINDOWS["training"]
    current_season = dates.between(pd.Timestamp(start), pd.Timestamp(end), inclusive="left")
    previous_season = dates.between(pd.Timestamp(PREVIOUS_SEASON_START),pd.Timestamp(PREVIOUS_SEASON_END),)
    if history.empty or not (current_season | previous_season).all():
        raise ValueError("Expected pitcher history within the two training windows.")
    complete_features = np.isfinite(history[features]).all(axis=1)
    known_pitch = history["pitch_type"].notna() & history["player_id"].notna()
    known_hand = history["p_throws"].isin(["L", "R"])
    history = history.loc[complete_features & known_pitch & known_hand]
    if history.empty:
        raise ValueError("No historical pitcher rows have complete features.")
    right_std, left_std = calculateStandardDeviation(history, features)
    std_by_hand = {"R": right_std, "L": left_std}
    for hand, deviations in std_by_hand.items():
        valid = np.isfinite(deviations).all(axis=1) & deviations.gt(0).all(axis=1)
        std_by_hand[hand] = deviations.loc[valid]
    # Apply recency weights separately to each pitcher's historical pitches.
    profiles = {}
    for pitcher_id, pitcher_rows in history.groupby("player_id"):
        averages = createWeightedAveragePitches(pitcher_rows)
        for _, profile in averages.iterrows():
            pitch_type = profile["pitch_type"]
            hand = profile["p_throws"]
            if pitch_type in std_by_hand[hand].index:
                profiles[(pitcher_id, pitch_type)] = profile
    return profiles, std_by_hand
