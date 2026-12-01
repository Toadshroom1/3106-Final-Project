import RetreiveStatcastData
import numpy as np
import pandas as pd
"""
This module provides functions to clean and preprocess Statcast data for hitters and pitchers. It includes functions to remove unnecessary columns, filter rows based on specific criteria, and create recency-weighted averages for pitch types. The cleaned data can be used for further analysis and similarity scoring.
Functions:
- cleanHitterData: Clean the data for a hitter player
- cleanPitcherData: Clean the data for a pitcher player
- removeColumns: Remove unnecessary columns from the data
- createWeightedAveragePitches: Create a recency-weighted average row for each pitch type
- removeRowsWithoutEvents: Remove rows where the 'events' column is empty or contains specific values that are not relevant for analysis
- setMissingExpectedSlugToZero: Set missing values in the 'estimated_slg_using_speedangle' column to zero as the blanks are strikeouts and we want to treat them as zero for analysis purposes"""

"""
This function cleans the data for a hitter player by retrieving the Statcast data for the specified date range and player ID, removing unnecessary columns, filtering rows based on specific criteria, and setting missing values in the 'estimated_slg_using_speedangle' column to zero.
Inputs:
- player: Player object representing the hitter
Outputs: 
- cleaned DataFrame
"""
def cleanHitterData(player):
        data = RetreiveStatcastData.getBatterData("2026-04-01", "2026-09-30", player.id)
        columns_to_keep = ['game_date', 'pitch_type', 'release_speed', 'release_pos_x', 'release_pos_z', 'events', 'description', 'zone', 'p_throws', 'pfx_x', 'pfx_z', 'effective_speed', 'release_spin_rate', 'release_extension', 'estimated_slg_using_speedangle', 'pitcher', 'game_pk', 'at_bat_number', 'pitch_number']
        data = removeColumns(data, columns_to_keep)
        data = removeRowsWithoutEvents(data)
        data = setMissingExpectedSlugToZero(data)
        return data

"""
This function cleans the data for a pitcher player by retrieving the Statcast data for the specified date range and player ID, removing unnecessary columns, and returning the cleaned DataFrame.
Inputs: 
- player: Player object representing the pitcher
Outputs: 
- cleaned DataFrame
"""
def cleanPitcherData(player):
        data = RetreiveStatcastData.getPitcherData("2026-04-01", "2026-09-30", player.id)
        columns_to_keep = ['game_date', 'pitch_type', 'release_speed', 'release_pos_x', 'release_pos_z', 'p_throws', 'pfx_x', 'pfx_z', 'effective_speed', 'release_spin_rate', 'release_extension']
        data = removeColumns(data, columns_to_keep)
        return data

"""
This function removes unnecessary columns from the data, keeping only the specified columns.
Inputs: 
- data: DataFrame containing the Statcast data
- columns_to_keep: A list of column names to keep in the DataFrame
Outputs:
- cleaned DataFrame
"""
def removeColumns(data, columns_to_keep):
    data = data[columns_to_keep]
    return data

"""
This function removes rows from the DataFrame where the 'events' column is empty or contains specific values that are not relevant for analysis. The function filters out rows with events such as 'walk', 'hit_by_pitch', 'sac_fly', 'sac_bunt', and 'catcher_interf'.
Inputs:
- data: DataFrame containing the Statcast data
Outputs:
- filtered DataFrame
"""
def removeRowsWithoutEvents(data):
    event_values = data['events'].astype(str).str.strip().str.lower()
    has_event = data['events'].notna() & event_values.ne('') & event_values.ne('walk') & event_values.ne('hit_by_pitch') & event_values.ne('sac_fly') & event_values.ne('sac_bunt') & event_values.ne('catcher_interf') & event_values.ne('intent_walk')
    return data[has_event]

"""
This function sets missing values in the 'estimated_slg_using_speedangle' column to zero, as the blanks represent strikeouts and we want to treat them as zero for analysis purposes.
Inputs:
- data: DataFrame containing the Statcast data
Outputs:
- DataFrame with missing values in 'estimated_slg_using_speedangle' set to zero
"""
def setMissingExpectedSlugToZero(data):
    data['estimated_slg_using_speedangle'] = data['estimated_slg_using_speedangle'].fillna(0)
    return data

"""
This function creates a recency-weighted average row for each pitch type in the DataFrame.
Inputs:
- data: DataFrame containing the Statcast data
Outputs:
- DataFrame with weighted averages for each pitch type
"""
def createWeightedAveragePitches(data):
    # Creates the weights of the numeric columns for each pitch type, with more recent games having a higher weight
    data = data.copy()
    data['game_date'] = pd.to_datetime(data['game_date'])
    data = data.sort_values('game_date', ascending=False)
    data['recency_weight'] = pd.Series(np.linspace(1.0, 0.85, len(data)), index=data.index)
    # Calculate the weighted average for each pitch type
    numeric_columns = data.select_dtypes(include='number').columns.drop('recency_weight')
    average_pitches = []
    for pitch_type, pitch_data in data.groupby('pitch_type'):
        weighted_values = pitch_data[numeric_columns].multiply( pitch_data['recency_weight'], axis=0)
        weights = pitch_data[numeric_columns].notna().multiply(pitch_data['recency_weight'], axis=0)
        average_pitch = weighted_values.sum().div(weights.sum())
        average_pitch['pitch_type'] = pitch_type
        average_pitch['p_throws'] = pitch_data['p_throws'].dropna().iloc[0]
        average_pitches.append(average_pitch)
    return pd.DataFrame(average_pitches).reset_index(drop=True)

"""
This function splits the data into 14 zones based on the 'zone' column. It creates a list of DataFrames, where each DataFrame corresponds to a specific zone (from 1 to 14).
Inputs:
- data: DataFrame containing the Statcast data
Outputs:
- List of DataFrames, each corresponding to a specific zone
"""
def splitDataByZone(data):
    # Split the data into 14 zones based on the 'zone' column
    zone_data = [data[data['zone'] == zone] for zone in range(1, 15)]
    return zone_data