import os
import pandas as pd
import numpy as np
from scipy.interpolate import interp1d
def process_csv_file(file_path):
    # Function to process a single csv file
    df = pd.read_csv(file_path, header=None, encoding='utf-8')

    deformation = float(df.iloc[0,0])
    type_of_load_raw = df.iloc[0,1]
    if type_of_load_raw == 'Point':
        type_of_load = 'point'
    elif type_of_load_raw == 'Uniform':
        type_of_load = 'uniform'
    else:
        raise ValueError(f"Unrecognized type {type_of_load_raw} in file {file_path}")

    time_voltage_data = df.iloc[1:].astype(float).values
    time_voltage_pairs = [tuple(row) for row in time_voltage_data]

    return (time_voltage_pairs, type_of_load, deformation)

def read_csv_files(path, sampling_rate, period):
    data_for_model = []
    all_data = [] # ((time,voltage), type, deformation) for each file

    if os.path.isdir(path):
        for filename in os.listdir(path):
            if filename.endswith('.csv'):
                file_path = os.path.join(path, filename)
                all_data.append(process_csv_file(file_path))
    elif os.path.isfile(path) and path.endswith('.csv'):
        all_data.append(process_csv_file(path))
    else:
        raise ValueError(f"The path provided is neither a CSV file nor a directory: {path}")

    interval = 1/sampling_rate
    data_for_model = interpolate_data(all_data, interval, period)
    return data_for_model

def interpolate_data(data, interval, period):
    interpolated_data = []

    for time_voltage, load_type, deformation in data:
        # Extract the time and voltage values
        time, voltage = zip(*time_voltage)

        interpolation_func = interp1d(time, voltage, kind='linear', fill_value='extrapolate')
        max_time = interval * (round(period/interval))
        new_time = np.arange(0, max_time, interval)
        new_voltage = interpolation_func(new_time)

        new_time_voltage = list(zip(new_time, new_voltage))
        interpolated_data.append((new_time_voltage, load_type, deformation))
    return interpolated_data
#%%
