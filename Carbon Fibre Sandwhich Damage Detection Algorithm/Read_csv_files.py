import os
import pandas as pd
import numpy as np
from scipy.interpolate import interp1d
def process_csv_file(file_path):
    # Function to process a single csv file
    df = pd.read_csv(file_path, header=None, encoding='utf-8')

    type_of_damage_raw = df.iloc[1,0]
    if type_of_damage_raw == 'crushcore_0.75':
        type_of_damage = 'Crush Core Damage - Size 0.75'
    elif type_of_damage_raw  == 'disbond_0.75':
        type_of_damage = 'Dis Bound Damage - Size 0.75'
    else:
        raise ValueError(f"Unrecognized type {type_of_damage_raw } in file {file_path}")

    time_current_data = df.iloc[2:].astype(float).values
    time_current_pairs = [tuple(row) for row in time_current_data]

    return (time_current_pairs, type_of_damage)


def read_csv_files(path, sampling_rate, period):
    data_for_model = []
    all_data = [] # ((time,voltage), type, deformation) for each file

    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            for filename in files:
                if filename.endswith('.csv'):
                    file_path = os.path.join(root, filename)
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

    for time_current_pairs, type_of_damage in data:
        # Extract the time and voltage values
        time, current = zip(*time_current_pairs)

        interpolation_func = interp1d(time, current, kind='linear', fill_value='interpolate')
        max_time = interval * (round(period/interval))
        new_time = np.arange(0, max_time, interval)
        new_time = np.arange(0, max_time, interval)
        new_current = interpolation_func(new_time)

        new_time_current = list(zip(new_time, new_current))
        interpolated_data.append((new_time_current, type_of_damage))
    return interpolated_data
#%%
