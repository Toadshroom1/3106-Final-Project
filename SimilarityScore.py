from Constants import *

# Gets the similarity score between two pitches
def getSimilarityScore(pitch1, pitch2):
    return similarityScore(pitch1, pitch2)

# Make sure that the correct handedness is being used for the pitcher when comparing pitches
def handedness(pitch1, pitch2):
    if pitch1.p_throws == pitch2.p_throws:
        return 1.0
    else:
        return 0.0

# Make sure that the pitch types are the same or similar when comparing pitches (Types in this case are fastball, breaking, and off-speed)
# Slight penalty for pitches that are similar but not the same type, and a larger penalty for pitches that are completely different types
def pitchType(pitch1, pitch2):
    if pitch1.pitch_type == pitch2.pitch_type:
        return 1.0
    elif (pitch1.pitch_type in fastball_types and pitch2.pitch_type in fastball_types) or (pitch1.pitch_type in breaking_types and pitch2.pitch_type in breaking_types) or (pitch1.pitch_type in off_speed_types and pitch2.pitch_type in off_speed_types):
        return 0.95
    else:
        return 0.0

# Normalize the difference between two values based on an acceptable range, returning a value between 0 and 1 where 0 means the values are identical and 1 means they are at the maximum acceptable difference.
def normalizedDifference(value1, value2, acceptable_range):
    diff = abs(value1 - value2)
    return min(diff / acceptable_range, 1.0)

# The following functions calculate the normalized differences for various pitch attributes, which are then used to compute the overall similarity score between two pitches. Each function takes two pitch objects and compares their respective attributes, returning a normalized score based on predefined acceptable ranges.
def normalizedReleaseSpeed(pitch1, pitch2):
    return normalizedDifference(pitch1.release_speed, pitch2.release_speed, RELEASE_SPEED_ACCEPTABLE_RANGE)

def normalizedReleasePosX(pitch1, pitch2):
    return normalizedDifference(pitch1.release_pos_x, pitch2.release_pos_x, RELEASE_POS_X_ACCEPTABLE_RANGE)

def normalizedReleasePosZ(pitch1, pitch2):
    return normalizedDifference(pitch1.release_pos_z, pitch2.release_pos_z, RELEASE_POS_Z_ACCEPTABLE_RANGE)

def normalizedMovementX(pitch1, pitch2):
    return normalizedDifference(pitch1.pfx_x, pitch2.pfx_x, MOVEMENT_X_ACCEPTABLE_RANGE)

def normalizedMovementZ(pitch1, pitch2):
    return normalizedDifference(pitch1.pfx_z, pitch2.pfx_z, MOVEMENT_Z_ACCEPTABLE_RANGE)

def normalizedEffectiveSpeed(pitch1, pitch2):
    return normalizedDifference(pitch1.effective_speed, pitch2.effective_speed, EFFECTIVE_SPEED_ACCEPTABLE_RANGE)

def normalizedSpinRate(pitch1, pitch2):
    return normalizedDifference(pitch1.release_spin_rate, pitch2.release_spin_rate, SPIN_RATE_ACCEPTABLE_RANGE)

def normalizedReleaseExtension(pitch1, pitch2):
    return normalizedDifference(pitch1.release_extension, pitch2.release_extension, RELEASE_EXTENSION_ACCEPTABLE_RANGE)

# Convert the average normalized difference into a similarity, then apply handedness and pitch type factors. For valid numeric inputs, 1 means identical pitches and 0 means no similarity.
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
