from numpy import std

import Hitter
import Pitcher
import CleanData
import RetreiveStatcastData
import StandardDeviation
from Constants import CSV_FOLDER
import TestWeights

'''cease = Pitcher.Pitcher("Dylan", "Cease")
bateman = Hitter.Hitter("Brett", "Bateman")
cease_data = cease.data
bateman_data = CleanData.cleanHitterData(bateman)
cease_data.to_csv(CSV_FOLDER / "cease_cleaned_statcast_data.csv", index=False)
bateman_data.to_csv(CSV_FOLDER / "bateman_cleaned_statcast_data.csv", index=False)
print(cease.pitches)

data = RetreiveStatcastData.getStatcastData("2026-04-01", "2026-04-30")
column_names = [
    "release_speed",
    "release_pos_x",
    "release_pos_z",
    "pfx_x",
    "pfx_z",
    "effective_speed",
    "release_spin_rate",
    "release_extension",
]
StandardDeviation.writeStandardDeviationToCSV(data, column_names, "standard_deviations")
'''