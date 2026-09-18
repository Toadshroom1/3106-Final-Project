import Hitter
import Pitcher
import CleanData

cease = Pitcher.Pitcher("Dylan", "Cease")
bateman = Hitter.Hitter("Brett", "Bateman")
cease_data = cease.data
bateman_data = CleanData.cleanHitterData(bateman)
cease_data.to_csv("cease_cleaned_statcast_data.csv", index=False)
bateman_data.to_csv("bateman_cleaned_statcast_data.csv", index=False)
print(cease.pitches)