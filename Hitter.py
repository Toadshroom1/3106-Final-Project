import Player
import CleanData

class Hitter(Player.Player):
    def __init__(self, firstName, lastName):
        super().__init__(firstName, lastName)
        self.data = CleanData.cleanHitterData(self)