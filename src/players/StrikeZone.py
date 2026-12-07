from src.data import CleanData
from src.prediction import SimilarityScore
"""
This module defines the StrikeZone class, which represents a baseball strike zone and is responsible for calculating the expected slugging percentage (xSLG) for each pitch type in different zones of the strike zone. The class utilizes the CleanData module to split the hitter's data by zone and calculate the xSLG for each pitch type in each zone.
Attributes:
- zones: A list of dictionaries mapping pitcher pitch types to lists of (xSLG, similarity score) tuples in each zone
- zone_data: A list of DataFrames containing the pitch data for each zone
Functions:
- setXSLGs: Save hitter pitches with similarity scores above 0.9 for each pitcher pitch type in each zone
- getZoneXSLG: Retrieve the xSLG for a specific zone number
"""

class StrikeZone:
    def __init__(self):
        self.zones = []
        self.zone_data = []
    """
    This function splits the hitter's data by zone and compares each historical pitch with the pitcher's representative pitches. Matches with similarity scores above 0.9 are stored as (xSLG, similarity score) tuples under the pitcher's pitch type.
    Inputs:
    - pitcher: A Pitcher object containing representative pitches
    - hitter: A Hitter object containing the hitter's data
    """
    def setXSLGs(self, pitcher, hitter):
        self.zone_data = CleanData.splitDataByZone(hitter.data)
        self.zones = []
        for zone in self.zone_data:
            zone_xslgs = {}
            for pitch in pitcher.pitches:
                matching_pitches = []
                for _, hitter_pitch in zone.iterrows():
                    similarity = SimilarityScore.similarityScore(pitch, hitter_pitch)
                    if similarity > 0.9:
                        matching_pitches.append((hitter_pitch['estimated_slg_using_speedangle'], similarity))
                if matching_pitches:
                    zone_xslgs[pitch.pitch_type] = matching_pitches
            self.zones.append(zone_xslgs)
    """
    Return the similarity-weighted mean xSLG for the selected zone and optional pitch type.
    Divide the sum of xSLG times similarity by the sum of similarities.
    Inputs:
    - zone_number: An integer representing the zone number (1-14)
    - pitch_type: An optional pitch type; None includes all pitch types
    Outputs:
    - The calculated xSLG for the selected matches, or -1 if there are no matches
    """
    def getZoneXSLG(self, zone_number, pitch_type=None):
        zone = self.zones[zone_number - 1]
        total_xslg = 0.0
        pitch_count = 0
        for stored_pitch_type, matching_pitches in zone.items():
            if pitch_type is None or stored_pitch_type == pitch_type:
                for xslg, similarity in matching_pitches:
                    total_xslg += xslg * similarity
                    pitch_count += similarity
        if pitch_count == 0:
            return -1
        return total_xslg / pitch_count
