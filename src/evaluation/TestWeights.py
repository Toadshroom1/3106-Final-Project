from src.data import RetreiveStatcastData
from src.players import Pitcher
from src.players import Hitter
import numpy as np
import pandas as pd
from src.Constants import *
from src.prediction.SimilarityScore import testSimilarityScoreWeights
from src.prediction.PitcherHistory import build_evaluation_pitcher_history

"""
Prepare Statcast player data and compare similarity weights, thresholds, and range multipliers on the validation split.
Functions:
- setup: Initialize the training data for pitchers and hitters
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
This function validates the similarity score weights by comparing the predicted weighted xSLG values for hitters in the validation set against their actual xSLG values. It calculates the mean absolute error (MAE) for each weight set and reports the number of predictions made and the shared MAE across all weight sets.
Inputs:
- similarity_threshold: The threshold for considering two pitches similar (default: 0.0)
Outputs:
- An absolute-error table with one row per validation pitch and one column per weight scheme.
"""
def validate_similarity_weights(similarity_threshold=0.0,range_multiplier=ACCEPTABLE_RANGE_MULTIPLIER):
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
    # Index historical cases by hitter and zone.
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
                similarity = testSimilarityScoreWeights(profile, case, weights, standard_deviations, range_multiplier)
                if similarity > similarity_threshold:
                    weighted_xslg += similarity * getattr(case, xslg)
                    similarity_sum += similarity
            if similarity_sum > 0:
                prediction = weighted_xslg / similarity_sum
                errors.loc[index, name] = abs(prediction - getattr(query, xslg))
    # Compare MAE on validation pitches predicted by every weight scheme.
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
- A dictionary mapping each threshold to its absolute-error table.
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

"""
This function tests the acceptable range multipliers for the similarity score weights, reporting the number of shared predictions and the mean absolute error (MAE) for each multiplier. It uses the validate_similarity_weights function to perform the validation for each multiplier.
Inputs:
- multipliers: A tuple of acceptable range multipliers to test
- similarity_threshold: The similarity threshold for validation
Outputs:
- A dictionary mapping each range multiplier to its absolute-error table.
"""
def test_acceptable_range_multipliers(multipliers, similarity_threshold=0.0):
    results = {}
    for multiplier in multipliers:
        if not np.isfinite(multiplier) or multiplier <= 0:
            raise ValueError("Range multipliers must be finite and positive.")
        print(f"\nAcceptable range multiplier = {multiplier:g}")
        results[multiplier] = validate_similarity_weights(similarity_threshold, range_multiplier=multiplier)
    if results:
        errors = pd.concat(results, axis=1)
        for scheme in errors.columns.get_level_values(1).unique():
            scheme_errors = errors.xs(scheme, axis=1, level=1)
            # Compare multipliers on the same validation pitches for this scheme.
            paired = scheme_errors.dropna()
            print(f"\n{scheme} | {len(paired):,} pitches predicted at every multiplier")
            for multiplier in results:
                print(f"  {multiplier:g}x | paired MAE = {paired[multiplier].mean():.4f}")
    return results

if __name__ == "__main__":
    test_acceptable_range_multipliers((0.5, 1.0, 1.5, 2.0, 2.5))


