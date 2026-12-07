from src.data.RetreiveStatcastData import getStatcastData
from src.Constants import CSV_FOLDER
import pandas as pd
import numpy as np

"""
This module provides functions to calculate the standard deviation for each pitch type and each specified column in the Statcast data, separated by pitcher handedness (left-handed and right-handed).
It also includes functions to write the calculated standard deviations to CSV files and to read Statcast data from a CSV file.
Functions:
- calculateStandardDeviation: Calculate the standard deviation for each pitch type and each specified column in the Statcast data, separated by pitcher handedness
- writeStandardDeviationToCSV: Write the calculated standard deviations to CSV files
- readStatcastDataFromCSV: Read Statcast data from a CSV file
"""

"""
This function calculates the standard deviation for each pitch type and each specified column in the Statcast data, separated by pitcher handedness (left-handed and right-handed).
The results are returned as two separate pandas DataFrames, one for right-handed pitchers and one for left-handed pitchers.
Inputs:
- data: A pandas DataFrame containing Statcast data for pitchs
- column_names: A list of column names for which to calculate the standard deviation
Outputs:
- right_std: A pandas DataFrame containing the standard deviations for right-handed pitchers, indexed by pitch type
- left_std: A pandas DataFrame containing the standard deviations for left-handed pitchers, indexed by pitch type
"""
def calculateStandardDeviation(data, column_names):
    rightHanded = data[data["p_throws"] == "R"].copy()
    leftHanded = data[data["p_throws"] == "L"].copy()
    right_std = rightHanded.groupby('pitch_type')[column_names].std()
    left_std = leftHanded.groupby('pitch_type')[column_names].std()
    return right_std, left_std

"""
This function writes the calculated standard deviations for each pitch type and each specified column to separate CSV files for right-handed and left-handed pitchers.
Inputs:
- data: A pandas DataFrame containing Statcast data for pitchs
- column_names: A list of column names for which to calculate the standard deviation
- output_file: The base name for the output CSV files
Outputs:
- Two CSV files are created in the specified CSV_FOLDER, one for right-handed pitchers and one for left-handed pitchers, containing the calculated standard deviations for each pitch type and each specified column.
"""
def writeStandardDeviationToCSV(data, column_names, output_file):
    right_std, left_std = calculateStandardDeviation(data, column_names)
    right_std.to_csv(CSV_FOLDER / f"{output_file}_right.csv", index=True)
    left_std.to_csv(CSV_FOLDER / f"{output_file}_left.csv", index=True)

"""
This function reads Statcast data from a CSV file and returns it as a pandas DataFrame.
Inputs:
- file_path: The path to the CSV file containing Statcast data
Outputs:
- A pandas DataFrame containing the Statcast data
"""
def readStatcastDataFromCSV(file_path):
    return pd.read_csv(file_path)
