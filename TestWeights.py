import RetreiveStatcastData
import Pitcher
import Hitter
import numpy as np
import pandas as pd
from CleanData import createWeightedAveragePitches
from Constants import CSV_FOLDER, PREVIOUS_SEASON_END, PREVIOUS_SEASON_START, WINDOWS
from SimilarityScore import testSimilarityScoreWeights
from StandardDeviation import calculateStandardDeviation

"""
This module provides a setup function to retrieve random pitcher and hitter IDs, create Player objects for each, and save their Statcast data to CSV files. The setup function retrieves 50 random pitcher and hitter IDs within the specified date range, creates Player objects for each ID, retrieves their Statcast data, and saves the combined data to CSV files in the specified CSV folder.
Functions:
- setup: Initialize the training data for pitchers and hitters
- build_evaluation_pitcher_history: Build a history of pitches thrown by opposing pitchers for evaluation purposes
"""

"""
This function initializes the training data for pitchers and hitters by retrieving random player IDs, creating Player objects, and saving their Statcast data to CSV files.
Inputs: None
Outputs: CSV files containing the combined Statcast data for pitchers and hitters
"""
def setup():
    pitchersIds = RetreiveStatcastData.getRandomPitcher("2026-04-01", "2026-09-30", 50)
    hittersIds = RetreiveStatcastData.getRandomHitter("2026-04-01", "2026-09-30", 50)
    pitchers = []
    for pitcherId in pitchersIds:
        pitchers.append(Pitcher.Pitcher(playerId=pitcherId))
    hitters = []
    for hitterId in hittersIds:
        hitters.append(Hitter.Hitter(playerId=hitterId))
    groups = [("training_pitchers.csv", pitchers), ("training_hitters.csv", hitters)]
    for filename, players in groups:
        frames = []
        for player in players:
            data = player.data.copy()
            data["player_id"] = player.id
            frames.append(data)
        combined_data = pd.concat(frames, ignore_index=True)
        combined_data.to_csv(CSV_FOLDER / filename, index=False)

"""
This function builds a history of pitches thrown by opposing pitchers for evaluation purposes. It retrieves the relevant pitch data from Statcast, filters it based on the opposing pitcher IDs found in the hitter splits, and saves the resulting history to a CSV file. The function also counts and reports the number of matches between the historical pitch data and the hitter splits.
Inputs: None
Outputs: CSV file containing the history of pitches thrown by opposing pitchers for evaluation purposes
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

"""
This function validates the similarity score weights by comparing the predicted weighted xSLG values for hitters in the validation set against their actual xSLG values. It calculates the mean absolute error (MAE) for each weight set and reports the number of predictions made and the shared MAE across all weight sets.
Inputs:
- similarity_threshold: The threshold for considering two pitches similar (default: 0.0)
Outputs:
- A DataFrame containing the absolute errors for each weight set and hitter in the validation set
"""
def validate_similarity_weights(similarity_threshold=0.0):
    splits = CSV_FOLDER / "splits"
    xslg = "estimated_slg_using_speedangle"
    profiles, standard_deviations = build_evaluation_pitcher_history()
    features = standard_deviations["R"].columns.tolist()
    weight_sets = {
        "equal": dict.fromkeys(features, 0.125),
        "speed": {
            "release_speed": 0.65,
            "release_pos_x": 0.05,
            "release_pos_z": 0.05,
            "pfx_x": 0.05,
            "pfx_z": 0.05,
            "effective_speed": 0.05,
            "release_spin_rate": 0.05,
            "release_extension": 0.05,
        },
        "spin_rate": {
            "release_speed": 0.05,
            "release_pos_x": 0.05,
            "release_pos_z": 0.05,
            "pfx_x": 0.05,
            "pfx_z": 0.05,
            "effective_speed": 0.05,
            "release_spin_rate": 0.65,
            "release_extension": 0.05,
        },
        "movement": {
            "release_speed": 0.05,
            "release_pos_x": 0.05,
            "release_pos_z": 0.05,
            "pfx_x": 0.35,
            "pfx_z": 0.35,
            "effective_speed": 0.05,
            "release_spin_rate": 0.05,
            "release_extension": 0.05,
        },
        "release_position": {
            "release_speed": 0.05,
            "release_pos_x": 0.35,
            "release_pos_z": 0.35,
            "pfx_x": 0.05,
            "pfx_z": 0.05,
            "effective_speed": 0.05,
            "release_spin_rate": 0.05,
            "release_extension": 0.05,
        },
        "combination": {
            "release_speed": 0.025,
            "release_pos_x": 0.30,
            "release_pos_z": 0.30,
            "pfx_x": 0.10,
            "pfx_z": 0.10,
            "effective_speed": 0.025,
            "release_spin_rate": 0.125,
            "release_extension": 0.025,
        },
        "release_extension": {
            "release_speed": 0.05,
            "release_pos_x": 0.05,
            "release_pos_z": 0.05,
            "pfx_x": 0.05,
            "pfx_z": 0.05,
            "effective_speed": 0.05,
            "release_spin_rate": 0.05,
            "release_extension": 0.65,
        },
    }
    history = pd.read_csv(splits / "hitters_training.csv")
    validation = pd.read_csv(splits / "hitters_validation.csv")
    history = history.loc[np.isfinite(history[features + [xslg]]).all(axis=1) & history["pitch_type"].notna() & history["p_throws"].isin(["L", "R"])]
    # Index April–June cases by hitter and zone for retrieval.
    cases_by_zone = {}
    for key, cases in history.groupby(["player_id", "zone"]):
        cases_by_zone[key] = list(cases.itertuples(index=False))
    errors = pd.DataFrame(index=validation.index, columns=list(weight_sets), dtype=float)
    missing_profiles = 0
    for index, query in enumerate(validation.itertuples(index=False)):
        profile = profiles.get((query.pitcher, query.pitch_type))
        if profile is None:
            missing_profiles += 1
            continue
        cases = cases_by_zone.get((query.player_id, query.zone), [])
        for name, weights in weight_sets.items():
            weighted_xslg = 0.0
            similarity_sum = 0.0
            for case in cases:
                similarity = testSimilarityScoreWeights(profile, case, weights, standard_deviations)
                if similarity > similarity_threshold:
                    weighted_xslg += similarity * getattr(case, xslg)
                    similarity_sum += similarity
            if similarity_sum > 0:
                prediction = weighted_xslg / similarity_sum
                errors.loc[index, name] = abs(prediction - getattr(query, xslg))
    # Compare MAE on the same validation pitches for both settings.
    shared = errors.dropna()
    for name in weight_sets:
        predicted = errors[name].count()
        coverage = predicted / len(validation) if len(validation) else 0.0
        print(f"{name}: {predicted:,} predictions ({coverage:.1%}), MAE = {errors[name].mean():.4f}, shared MAE = {shared[name].mean():.4f}")
    return errors

"""
This function tests the similarity score weights across multiple thresholds, reporting the number of shared predictions and the mean absolute error (MAE) for each threshold. It uses the validate_similarity_weights function to perform the validation for each threshold.
Inputs:
- thresholds: A tuple of similarity thresholds to test
Outputs:
- A dictionary containing the absolute errors for each weight set and hitter in the validation set for each threshold
"""
def test_similarity_thresholds(thresholds):
    results = {}
    # Use the same validation data and weight schemes for every threshold.
    for threshold in thresholds:
        print(f"\nSimilarity threshold: {threshold:.2f}")
        errors = validate_similarity_weights(threshold)
        print(f"Shared predictions: {len(errors.dropna()):,}")
        results[threshold] = errors
    return results


