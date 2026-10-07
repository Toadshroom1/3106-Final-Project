import RetreiveStatcastData

"""
This module defines the Player class, which represents a baseball player with attributes for first name, last name, and player ID.
"""
class Player:
    def __init__(self, firstName, lastName):
        self.firstName = firstName
        self.lastName = lastName
        self.id = RetreiveStatcastData.findPlayerId(firstName, lastName)
    