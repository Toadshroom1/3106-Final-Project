import Player
import CleanData

class Pitcher(Player.Player):
    def __init__(self, firstName, lastName):
        super().__init__(firstName, lastName)
        self.data = CleanData.cleanPitcherData(self)
        self.pitches = CleanData.createWeightedAveragePitches(self.data)
