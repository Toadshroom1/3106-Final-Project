from src.players import Player
from src.data import CleanData
from src.players import Pitch

"""
This module defines the Pitcher class, which represents a baseball pitcher and inherits from the Player class. The Pitcher class is responsible for retrieving and cleaning the pitcher's data, as well as creating Pitch objects based on the cleaned data.
The class utilizes the CleanData module to clean the pitcher's data and create weighted average pitches, which are then stored as Pitch objects in the pitches attribute.
Attributes:
- data: The raw data for the pitcher
- pitches: A list of Pitch objects created from the cleaned data
"""

class Pitcher(Player.Player):
    def __init__(self, firstName=None, lastName=None, playerId=None):
        super().__init__(firstName, lastName, playerId)
        self.data = CleanData.cleanPitcherData(self)
        self.pitches = self.createPitches()

    """
    This method creates a list of Pitch objects based on the cleaned data for the pitcher. It calculates the weighted average pitches using the CleanData module and iterates through the resulting DataFrame to create Pitch objects for each row.
    Returns:
        A list of Pitch objects.
    """
    def createPitches(self):
        average_pitches = CleanData.createWeightedAveragePitches(self.data)
        return [
            Pitch.Pitch(
                row['pitch_type'],
                row['release_speed'],
                row['release_pos_x'],
                row['release_pos_z'],
                row['p_throws'],
                row['pfx_x'],
                row['pfx_z'],
                row['effective_speed'],
                row['release_spin_rate'],
                row['release_extension']
            )
            for _, row in average_pitches.iterrows()
        ]

