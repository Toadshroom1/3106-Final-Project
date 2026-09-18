from pybaseball import statcast_pitcher
from pybaseball import statcast_batter
from pybaseball import playerid_lookup

# Retrieve the player ID using the player's first and last name
def findPlayerId(firstName, lastName):
	player = playerid_lookup(lastName, firstName)
	return player["key_mlbam"].iloc[0]

# Retrieve the Statcast data for a pitcher player within a specified date range
def getPitcherData(start_date, end_date, playerId):
	return statcast_pitcher(start_date, end_date, playerId)

# Retrieve the Statcast data for a batter player within a specified date range
def getBatterData(start_date, end_date, playerId):
    return statcast_batter(start_date, end_date, playerId)
