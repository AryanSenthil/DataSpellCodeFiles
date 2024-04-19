import os
import pathlib

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import tensorflow as tf

from tensorflow.keras import layers
from tensorflow.keras import models
from IPython import display

def train_model(directory, random_seed):
    # set the seed value for experiment reproducibility
    seed = random_seed
    tf.random.set_seed(seed)
    np.random.seed(seed)
    data_dir = pathlib.Path(directory)
    if not data_dir.exists():
        raise FileNotFoundError(f"The directory {data_dir} does not exist.")
    else:
        print(f"The directory {data_dir} exists and is ready for dataset creation.")
    def get_audio_length(directory):
        for subdir in os.listdir(directory):
            subdir_path = os.path.join(directory, subdir)
            if os.path.isdir(subdir_path):
                for filename in os.listdir(subdir_path):
                    if filename.endswith('.wav'):
                        file_path = os.path.join(subdir_path, filename)
                        audio_binary = tf.io.read_file(file_path)
                        waveform, sample_rate = tf.audio.decode_wav(audio_binary)
                        return waveform.shape[0], sample_rate
    return None  # In case there are no audio files

    def num_files(directory):
        total_num_files = 0  # Initialize a counter for the total number of files
    for subdir in os.listdir(directory):
        subdir_path = os.path.join(directory, subdir)
        # Make sure we're looking at a directory
        if os.path.isdir(subdir_path):
            audio_files = [f for f in os.listdir(subdir_path) if f.endswith('.wav')]
            total_num_files += len(audio_files)  # Add the count from this subdirectory

    if total_num_files > 0:
        return total_num_files
    else:
        return None  # Or you could return 0 to indicate no files found

    audio_length, sample_rate = get_audio_length(data_dir)
    num_files = num_files(data_dir)

    if audio_length is None:
        raise FileNotFoundError(f"There are no audio files in {data_dir}")
    else:
        print(f"The audio length in {data_dir} is {audio_length} and the sample rate is {sample_rate}")

    if num_files is None:
        raise FileNotFoundError(f"There is an error with the no of files in {data_dir}")
    else:
        print(f"The no of files is {num_files}")

    train_ds, val_ds = tf.keras.utils.audio_dataset_from_directory(
        directory=data_dir,
        batch_size = 1,
        validation_split=0.2,
        seed=0,
        output_sequence_length=audio_length,
        subset = 'both'
    )
    # this dataset contains only a single axis so lets drop the extra axis
    def squeeze(audio, labels):
        audio = tf.squeeze(audio, axis = -1)
        return audio,labels

    train_ds = train_ds.map(squeeze, tf.data.AUTOTUNE)
    val_ds = val_ds.map(squeeze, tf.data.AUTOTUNE)
    # use `Dataset.shard` to split the validation set into two halves.
    test_ds = val_ds.shard(num_shards=2, index=0)
    val_ds = val_ds.shard(num_shards=2, index=1)
    def get_spectrogram(waveform):
        # Convert the waveform to a spectrogram via a STFT.
        spectrogram = tf.signal.stft(
            waveform, frame_length=255, frame_step=128)
        # Obtain the magnitude of the STFT.
        spectrogram = tf.abs(spectrogram)
        # Add a `channels` dimension, so that the spectrogram can be used
        # as image-like input data with convolution layers (which expect
        # shape (`batch_size`, `height`, `width`, `channels`).
        spectrogram = spectrogram[..., tf.newaxis]
        return spectrogram

    def make_spec_ds(ds):
        return ds.map(
            map_func=lambda audio,label: (get_spectrogram(audio), label),
            num_parallel_calls=tf.data.AUTOTUNE)

    train_spectrogram_ds = make_spec_ds(train_ds)
    val_spectrogram_ds = make_spec_ds(val_ds)
    test_spectrogram_ds = make_spec_ds(test_ds)
    label_names = np.array(train_ds.class_names)

    for example_spectrograms, example_spect_labels in train_spectrogram_ds.take(1):
        break
    input_shape = example_spectrograms.shape[1:]
    num_labels = len(label_names)
    train_spectrogram_ds = train_spectrogram_ds.cache().shuffle(10000).prefetch(tf.data.AUTOTUNE)
    val_spectrogram_ds = val_spectrogram_ds.cache().prefetch(tf.data.AUTOTUNE)
    test_spectrogram_ds = test_spectrogram_ds.cache().prefetch(tf.data.AUTOTUNE)
    norm_layer = layers.Normalization()
    norm_layer.adapt(data=train_spectrogram_ds.map(map_func=lambda spec, label:spec))

    model = models.Sequential([
        layers.Input(shape=input_shape),
        # downsample the input
        layers.Resizing(32,32),
        norm_layer,
        layers.Conv2D(32,3,activation='relu'),
        layers.Conv2D(64,3,activation='relu'),
        layers.MaxPooling2D(),
        layers.Dropout(0.25),
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(num_labels),
    ])
    model.summary()
    model.compile(
        optimizer=tf.keras.optimizers.Adam(),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
        metrics=['accuracy'],
    )
    EPOCHS = 10
    history = model.fit(
        train_spectrogram_ds,
        validation_data=val_spectrogram_ds,
        epochs=EPOCHS,
        callbacks=tf.keras.callbacks.EarlyStopping(verbose=1, patience=2),
    )
    model.evaluate(test_spectrogram_ds, return_dict=True)

    return model

#%%
