"""
This module defines the Pitch class, which represents a baseball pitch with various attributes such as pitch type, release speed, release position, and spin rate.
The class is used to encapsulate the data related to a pitch and can be utilized in similarity scoring and analysis of pitches.
"""
class Pitch:
    def __init__(self, pitch_type, release_speed, release_pos_x, release_pos_z, p_throws, pfx_x, pfx_z, effective_speed, release_spin_rate, release_extension):
        self.pitch_type = pitch_type
        self.release_speed = release_speed
        self.release_pos_x = release_pos_x
        self.release_pos_z = release_pos_z
        self.p_throws = p_throws
        self.pfx_x = pfx_x
        self.pfx_z = pfx_z
        self.effective_speed = effective_speed
        self.release_spin_rate = release_spin_rate
        self.release_extension = release_extension