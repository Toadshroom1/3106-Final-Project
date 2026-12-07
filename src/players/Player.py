from src.data import RetreiveStatcastData

"""
This module defines the Player class, which represents a baseball player with attributes for first name, last name, and player ID.
"""
class Player:
    def __init__(self, firstName=None, lastName=None, playerId=None):
        self.firstName = firstName
        self.lastName = lastName
        if playerId is not None:
            self.id = int(playerId)
        else:
            self.id = RetreiveStatcastData.findPlayerId(firstName, lastName)
    
