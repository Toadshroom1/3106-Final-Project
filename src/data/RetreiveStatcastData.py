from pybaseball import statcast_pitcher
from pybaseball import statcast_batter
from pybaseball import playerid_lookup
from pybaseball import statcast
import random

"""
This module provides functions to retrieve Statcast data for pitchers and batters, as well as to find player IDs based on their names. It uses the pybaseball library to access the Statcast data.
Functions:
- findPlayerId: Find the MLB player ID based on their first and last name
- getPitcherData: Retrieve Statcast data for a pitcher within a specified date range
- getBatterData: Retrieve Statcast data for a batter within a specified date range
- getStatcastData: Retrieve general Statcast data within a specified date range
- getRandomHitter: Retrieve a list of random hitter IDs within a specified date range
- getRandomPitcher: Retrieve a list of random pitcher IDs within a specified date range
"""
# Find the MLB player ID based on their first and last name
def findPlayerId(firstName, lastName):
    players = playerid_lookup(lastName.strip(), firstName.strip())
    player_ids = players["key_mlbam"].dropna().unique()
    if len(player_ids) != 1:
        raise ValueError(f"Expected one MLB player for {firstName} {lastName}.")
    return int(player_ids[0])

# Retrieve the Statcast data for a pitcher player within a specified date range
def getPitcherData(start_date, end_date, playerId):
	return statcast_pitcher(start_date, end_date, playerId)

# Retrieve the Statcast data for a batter player within a specified date range
def getBatterData(start_date, end_date, playerId):
    return statcast_batter(start_date, end_date, playerId)

def getStatcastData(start_date, end_date):
	return statcast(start_dt=start_date, end_dt=end_date)

# Retrieve a list of random hitter IDs within a specified date range
def getRandomHitter(start_date, end_date, iterations):
    data = statcast(start_date, end_date)
    hitterIds = data["batter"].dropna().unique().tolist()
    hitters = []
    for hitterId in random.sample(hitterIds, iterations):
        hitters.append(int(hitterId))
    return hitters

# Retrieve a list of random pitcher IDs within a specified date range
def getRandomPitcher(start_date, end_date, iterations):
	data = statcast(start_date, end_date)
	pitcherIds = data["pitcher"].dropna().unique().tolist()
	pitchers = []
	for hitterId in random.sample(pitcherIds, iterations):
		pitchers.append(int(hitterId))
	return pitchers
