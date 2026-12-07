from src.Constants import *
from src.data.StandardDeviation import readStatcastDataFromCSV

"""
This module provides functions to calculate similarity scores between two pitches based on various pitch characteristics and their standard deviations.
It includes functions to calculate the acceptable range for each pitch characteristic, normalize differences between pitch characteristics, and compute an overall similarity score between two pitches.
Functions:
- getAcceptableRange: Calculate the acceptable range for a given pitch and column based on standard deviations
- handedness: Calculate the similarity score based on the handedness of two pitches
- pitchType: Calculate the similarity score based on the pitch types of two pitches
- normalizedDifference: Normalize the difference between two values based on an acceptable range
- normalized{Variable}: Calculate the normalized difference in {variable} between two pitches
- similarityScore: Calculate the overall similarity score between two pitches based on their characteristics
"""

# Loads the standard deviation data
STANDARD_DEVIATIONS = {
    "L": readStatcastDataFromCSV(
        CSV_FOLDER / "standard_deviations_left.csv"
    ).set_index("pitch_type"),
    "R": readStatcastDataFromCSV(
        CSV_FOLDER / "standard_deviations_right.csv"
    ).set_index("pitch_type"),
}

"""
This function calculates the acceptable range for a given pitch and column based on the standard deviations for the pitcher's handedness and the pitch type.
Inputs:
- pitch: A pitch object
- column: The name of the column for which to calculate the acceptable range
Outputs:
- The acceptable range for the specified pitch and column
"""
def getAcceptableRange(pitch, column):
    std = STANDARD_DEVIATIONS[pitch.p_throws].loc[pitch.pitch_type, column]
    return std * ACCEPTABLE_RANGE_MULTIPLIER

"""
This function gives 1 if the two pitches have the same handedness, and 0 otherwise.
Inputs:
- pitch1: The first pitch object
- pitch2: The second pitch object
Outputs:
- The similarity score between the two pitches
"""
def handedness(pitch1, pitch2):
    if pitch1.p_throws == pitch2.p_throws:
        return 1.0
    else:
        return 0.0

"""
Return 1.0 for identical pitch types, SAME_PITCH_TYPE_WEIGHT for types in the same family, and 0.0 otherwise.
Inputs:
- pitch1: The first pitch object
- pitch2: The second pitch object
Outputs:
- The similarity score between the two pitches
"""
def pitchType(pitch1, pitch2):
    if pitch1.pitch_type == pitch2.pitch_type:
        return 1.0
    elif (pitch1.pitch_type in fastball_types and pitch2.pitch_type in fastball_types) or (pitch1.pitch_type in breaking_types and pitch2.pitch_type in breaking_types) or (pitch1.pitch_type in off_speed_types and pitch2.pitch_type in off_speed_types):
        return SAME_PITCH_TYPE_WEIGHT
    else:
        return 0.0

"""
Divide the absolute difference by the acceptable range and cap the result at 1.0.
Inputs:
- value1: The first value
- value2: The second value
- acceptable_range: The acceptable range for the difference
Outputs:
- The normalized difference between the two values
"""
def normalizedDifference(value1, value2, acceptable_range):
    diff = abs(value1 - value2)
    return min(diff / acceptable_range, 1.0)

"""
These helpers calculate the normalized difference for one feature at a time.
Inputs:
- pitch1: The first pitch object
- pitch2: The second pitch object
Outputs:
- The normalized difference between the two pitches
"""
def normalizedReleaseSpeed(pitch1, pitch2):
    return normalizedDifference(pitch1.release_speed, pitch2.release_speed, getAcceptableRange(pitch1, "release_speed"))

def normalizedReleasePosX(pitch1, pitch2):
    return normalizedDifference(pitch1.release_pos_x, pitch2.release_pos_x, getAcceptableRange(pitch1, "release_pos_x"))

def normalizedReleasePosZ(pitch1, pitch2):
    return normalizedDifference(pitch1.release_pos_z, pitch2.release_pos_z, getAcceptableRange(pitch1, "release_pos_z"))

def normalizedMovementX(pitch1, pitch2):
    return normalizedDifference(pitch1.pfx_x, pitch2.pfx_x, getAcceptableRange(pitch1, "pfx_x"))

def normalizedMovementZ(pitch1, pitch2):
    return normalizedDifference(pitch1.pfx_z, pitch2.pfx_z, getAcceptableRange(pitch1, "pfx_z"))

def normalizedEffectiveSpeed(pitch1, pitch2):
    return normalizedDifference(pitch1.effective_speed, pitch2.effective_speed, getAcceptableRange(pitch1, "effective_speed"))

def normalizedSpinRate(pitch1, pitch2):
    return normalizedDifference(pitch1.release_spin_rate, pitch2.release_spin_rate, getAcceptableRange(pitch1, "release_spin_rate"))

def normalizedReleaseExtension(pitch1, pitch2):
    return normalizedDifference(pitch1.release_extension, pitch2.release_extension, getAcceptableRange(pitch1, "release_extension"))

"""
This function calculates the overall similarity score between two pitches based on their handedness, pitch type, and various pitch characteristics.
The score is a weighted average of the normalized differences in each characteristic, with penalties for differences in handedness and pitch type.
Inputs:
- pitch1: The first pitch object
- pitch2: The second pitch object
Outputs:
- The similarity score between the two pitches
"""
def similarityScore(pitch1, pitch2):
    handedness_score = handedness(pitch1, pitch2)
    pitch_type_score = pitchType(pitch1, pitch2)
    release_speed_score = normalizedReleaseSpeed(pitch1, pitch2)
    release_pos_x_score = normalizedReleasePosX(pitch1, pitch2)
    release_pos_z_score = normalizedReleasePosZ(pitch1, pitch2)
    movement_x_score = normalizedMovementX(pitch1, pitch2)
    movement_z_score = normalizedMovementZ(pitch1, pitch2)
    effective_speed_score = normalizedEffectiveSpeed(pitch1, pitch2)
    spin_rate_score = normalizedSpinRate(pitch1, pitch2)
    release_extension_score = normalizedReleaseExtension(pitch1, pitch2)
    average_difference = (release_speed_score * RELEASE_SPEED_WEIGHT + release_pos_x_score * RELEASE_POS_X_WEIGHT + release_pos_z_score * RELEASE_POS_Z_WEIGHT + movement_x_score * MOVEMENT_X_WEIGHT + movement_z_score * MOVEMENT_Z_WEIGHT + effective_speed_score * EFFECTIVE_SPEED_WEIGHT + spin_rate_score * SPIN_RATE_WEIGHT + release_extension_score * RELEASE_EXTENSION_WEIGHT) / (RELEASE_SPEED_WEIGHT + RELEASE_POS_X_WEIGHT + RELEASE_POS_Z_WEIGHT + MOVEMENT_X_WEIGHT + MOVEMENT_Z_WEIGHT + EFFECTIVE_SPEED_WEIGHT + SPIN_RATE_WEIGHT + RELEASE_EXTENSION_WEIGHT)
    total_score = (handedness_score * pitch_type_score * (1.0 - average_difference))
    return total_score

"""
This function tests the similarity score weights by calculating the similarity score between two pitches using the provided weights and standard deviations. It normalizes the differences in each pitch characteristic based on the acceptable range and computes a weighted average of these differences to produce an overall similarity score.
Inputs: pitch1, pitch2, weights, standard_deviations, range_multiplier
Outputs: The similarity score between the two pitches
"""
def testSimilarityScoreWeights(pitch1, pitch2, weights, standard_deviations, range_multiplier=ACCEPTABLE_RANGE_MULTIPLIER):
    features = ("release_speed", "release_pos_x", "release_pos_z", "pfx_x", "pfx_z", "effective_speed", "release_spin_rate", "release_extension")
    total_weight = 0.0
    for feature in features:
        weight = weights[feature]
        total_weight += weight
    # Use the representative pitch's handedness and pitch type for normalization.
    deviations = standard_deviations[pitch1.p_throws].loc[pitch1.pitch_type]
    weighted_difference = 0.0
    for feature in features:
        acceptable_range = deviations[feature] * range_multiplier
        difference = normalizedDifference(getattr(pitch1, feature), getattr(pitch2, feature), acceptable_range)
        weighted_difference += difference * weights[feature]
    average_difference = weighted_difference / total_weight
    return handedness(pitch1, pitch2) * pitchType(pitch1, pitch2) * (1.0 - average_difference)
