import Player
import CleanData
import StrikeZone

class Hitter(Player.Player):
    def __init__(self, firstName=None, lastName=None, playerId=None):
        super().__init__(firstName, lastName, playerId)
        self.data = CleanData.cleanHitterData(self)
