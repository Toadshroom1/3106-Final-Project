import numpy as np
from src.prediction.SimilarityScore import testSimilarityScoreWeights

"""
This function predicts the expected xSLG for a given hitter-pitcher matchup based on the pitcher's profile, historical cases, and specified weights. It calculates a weighted average of the xSLG values from similar pitches, considering only those with positive similarity scores. The function returns the predicted xSLG and the count of matching cases used in the prediction.
Inputs:
- profile: The pitcher's profile containing historical pitch data
- cases: A list of historical cases for the hitter in the same zone
- weights: A dictionary of weights for the similarity score calculation
- deviations: A dictionary of standard deviations for the pitch attributes
- target: The target attribute to predict (e.g., "estimated_slg_using_speedangle")
- additional_profiles: A tuple of additional pitcher profiles to consider
Outputs:
- The similarity-weighted xSLG and the number of matching historical cases.
  Each case uses its best profile score.
  Return (np.nan, 0) when no case has positive similarity.
"""
def predict_zone(profile, cases, weights, deviations, target, additional_profiles=()):
    # Count and weight only cases with positive similarity.
    profiles = (profile, *additional_profiles)
    weighted_xslg = 0.0
    total_similarity = 0.0
    match_count = 0
    for case in cases:
        # Keep the highest similarity across the pitcher profiles.
        similarity = float("-inf")
        for candidate in profiles:
            candidate_similarity = testSimilarityScoreWeights(candidate, case, weights, deviations)
            if candidate_similarity > similarity:
                similarity = candidate_similarity
        if similarity > 0.0:
            weighted_xslg += similarity * getattr(case, target)
            total_similarity += similarity
            match_count += 1
    if total_similarity == 0.0:
        return np.nan, match_count
    return weighted_xslg / total_similarity, match_count
