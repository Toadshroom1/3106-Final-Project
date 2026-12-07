from src.players import Player
from src.data import CleanData
from src.players import StrikeZone

# Hitter class represents a baseball hitter player, inheriting from the Player class. It initializes the hitter's data by cleaning the raw Statcast data specific to hitters.
class Hitter(Player.Player):
    def __init__(self, firstName=None, lastName=None, playerId=None):
        super().__init__(firstName, lastName, playerId)
        self.data = CleanData.cleanHitterData(self)
