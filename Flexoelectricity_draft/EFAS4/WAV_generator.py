import os
import pandas as pd
import numpy as np
import tensorflow as tf

def extract_data_and_type(data_list):
    new_data = []
    for time_voltage, load_type, _ in data_list:
        voltage_data = [v for _,v in time_voltage]
        new_data.append((voltage_data, load_type))
    return new_data

# Normalize the Data
def normalize_data(data):
    max_val = np.max((np.abs(data)))
    return data / max_val

# Convert to wav files
def convert_to_wave(normalized_data, time_interval):
    sample_rate = tf.cast(int(1/time_interval), tf.int32)

    audio_tensor = tf.convert_to_tensor(normalized_data, dtype=tf.float32)
    audio_tensor = tf.reshape(audio_tensor, (-1,1)) # Ensure correct shape for audio encoding
    return tf.audio.encode_wav(audio_tensor, sample_rate)

# I took this from
# tf.audio.encode_wav(
#     audio: _atypes.TensorFuzzingAnnotation[_atypes.Float32],
# sample_rate: _atypes.TensorFuzzingAnnotation[_atypes.Int32],
# name=None
# ) -> _atypes.TensorFuzzingAnnotation[_atypes.String]

def wav_generator(data, sampling_rate):
    classification_data = extract_data_and_type(data)
    # Normalize the data
    normalized_data = [(normalize_data(voltage_sequence), load_type) for voltage_sequence, load_type in classification_data]
    # Generate WAV files
    time_interval = 1 / sampling_rate
    wav_files = [(convert_to_wave(voltage_sequence, time_interval), load_type) for voltage_sequence, load_type in normalized_data]
    return wav_files

#%%

#%%
