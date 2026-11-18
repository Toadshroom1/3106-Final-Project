import RetreiveStatcastData
import Pitcher
import Hitter
import pandas as pd
from Constants import CSV_FOLDER

"""
This module provides a setup function to retrieve random pitcher and hitter IDs, create Player objects for each, and save their Statcast data to CSV files. The setup function retrieves 50 random pitcher and hitter IDs within the specified date range, creates Player objects for each ID, retrieves their Statcast data, and saves the combined data to CSV files in the specified CSV folder.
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


