import os
import pandas as pd
import numpy as np
import tensorflow as tf
from scipy.signal import find_peaks
from sklearn.model_selection import train_test_split

class DataProcessor:
    def __init__(self, data):
        self.data = data
        self.time = []
        self.voltage = []
        self.voltage_peak_values= []
        self.load_type = []
        self.deformation = []
        self.combined_data = ()

    def time_voltage_data(self):
        for time_voltage, load, deformation in self.data:
            time = [t for t,_ in time_voltage]
            voltage = [v for _,v in time_voltage]
            self.time.append(time)
            self.voltage.append(voltage)
            self.load_type.append(load)
            self.deformation.append(deformation)

    def convert_to_array(self):
        self.time = [np.array(t) for t in self.time]
        self.voltage = [np.array(v) for v in self.voltage]

    def calculate_voltage_peak_to_peak(self):
        combined_data_list = []
        for voltage, load, deformation in zip(self.voltage,self.load_type,self.deformation):
            if load == 'point':
                load_value = 0.0
            elif load == 'uniform':
                load_value = 1.0
            prominence = 0
            low_peaks, _ = find_peaks(-voltage, prominence=prominence)
            high_peaks, _ = find_peaks(voltage, prominence=prominence)
            min_length = min(len(low_peaks), len(high_peaks))

            low_y = voltage[low_peaks][:min_length]
            high_y = voltage[high_peaks][:min_length]

            peak_to_peak_values = abs(low_y - high_y)

            combined_data_list.extend([(peak,load_value,deformation) for peak in peak_to_peak_values])

        # converting the list to a numpy array after the loop
        self.combined_data = np.array(combined_data_list)

def train_model(data, train_size, test_size, valid_size, random_state):
    dp = DataProcessor(data)
    dp.time_voltage_data()
    dp.convert_to_array()
    dp.calculate_voltage_peak_to_peak()

    combined_data = dp.combined_data
    peaks = combined_data[:, 0]
    load_type = combined_data[:, 1]
    deformation = combined_data[:, 2]

    # Split data into training, validation, and test sets
    valid_size_adjusted = valid_size / (train_size + valid_size)
    combined_features = np.column_stack((load_type, peaks))

    combined_train_valid, combined_test, y_train_valid, y_test = train_test_split(
        combined_features, deformation, test_size=test_size, random_state=random_state)
    combined_train, combined_valid, y_train, y_valid = train_test_split(
        combined_train_valid, y_train_valid, test_size=valid_size_adjusted, random_state=random_state)

    # seperate into wide and deep features after splitting
    X_train_wide, X_train_deep = combined_train[:,0], combined_train[:,1]
    X_valid_wide, X_valid_deep = combined_valid[:,0], combined_valid[:,1]
    X_test_wide, X_test_deep = combined_test[:,0], combined_test[:,1]

    hidden_layer_sizes = [0]*3
    hidden_layer_sizes[0] = round((2/3)*len(peaks) + len(deformation)) #2/3 input + output length
    hidden_layer_sizes[1] = round(hidden_layer_sizes[0]/10)
    hidden_layer_sizes[2] = round(hidden_layer_sizes[1]/10)
    input_wide = tf.keras.layers.Input(shape=[1])
    input_deep = tf.keras.layers.Input(shape=[1])

    # normalization
    norm_layer_wide = tf.keras.layers.Normalization()
    norm_layer_deep = tf.keras.layers.Normalization()
    norm_wide = norm_layer_wide(input_wide)
    norm_deep = norm_layer_deep(input_deep)

    # layers of the regression Model
    hidden1 = tf.keras.layers.Dense(hidden_layer_sizes[0], activation='relu')(input_deep)
    hidden2 = tf.keras.layers.Dense(hidden_layer_sizes[0], activation='relu')(hidden1)
    hidden3 = tf.keras.layers.Dense(hidden_layer_sizes[1], activation='relu')(hidden2)
    hidden4 = tf.keras.layers.Dense(hidden_layer_sizes[2], activation='relu')(hidden3)

    concat = tf.keras.layers.concatenate([norm_wide, hidden4])
    output = tf.keras.layers.Dense(1)(concat)
    model = tf.keras.Model(inputs=[input_wide, input_deep], outputs=[output])
    optimizer = tf.keras.optimizers.Adam(learning_rate=1e-3)
    model.compile(loss="mse", optimizer=optimizer, metrics=["RootMeanSquaredError"])
    norm_layer_wide.adapt(X_train_wide)
    norm_layer_deep.adapt(X_train_deep)
    model.summary()
    history = model.fit((X_train_wide, X_train_deep), y_train, epochs=30, validation_data=((X_valid_wide, X_valid_deep), y_valid))
    model.test = model.evaluate((X_test_wide, X_test_deep), y_test)

    return model











































#%%
