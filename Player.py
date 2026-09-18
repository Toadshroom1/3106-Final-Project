import RetreiveStatcastData

# Define a Player class to represent a baseball player with attributes for first name, last name, type (hitter or pitcher), and player ID
class Player:
    def __init__(self, firstName, lastName):
        self.firstName = firstName
        self.lastName = lastName
        self.id = RetreiveStatcastData.findPlayerId(firstName, lastName)
    