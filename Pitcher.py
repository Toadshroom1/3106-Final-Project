import Player
import CleanData
import Pitch

class Pitcher(Player.Player):
    def __init__(self, firstName, lastName):
        super().__init__(firstName, lastName)
        self.data = CleanData.cleanPitcherData(self)
        self.pitches = self.createPitches()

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

