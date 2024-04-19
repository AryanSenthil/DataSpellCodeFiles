import os
import pathlib
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure reproducibility
def set_seed(seed=42):
    tf.random.set_seed(seed)
    np.random.seed(seed)

# Get the length and sample rate of the first audio file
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
    return None, None

# Count the number of audio files
def count_audio_files(directory):
    total_files = 0
    for subdir in os.listdir(directory):
        subdir_path = os.path.join(directory, subdir)
        if os.path.isdir(subdir_path):
            audio_files = [f for f in os.listdir(subdir_path) if f.endswith('.wav')]
            total_files += len(audio_files)
    return total_files

# Convert waveforms to spectrograms
def get_spectrogram(waveform):
    spectrogram = tf.signal.stft(waveform, frame_length=255, frame_step=128)
    spectrogram = tf.abs(spectrogram)
    return spectrogram[..., tf.newaxis]

def preprocess_dataset(dataset):
    return dataset.map(lambda audio, label: (get_spectrogram(audio), label), num_parallel_calls=tf.data.AUTOTUNE)

# Define the model
def build_model(input_shape, num_labels):
    norm_layer = layers.Normalization()
    model = models.Sequential([
        layers.Input(shape=input_shape),
        layers.Resizing(32, 32),
        norm_layer,
        layers.Conv2D(32, 3, activation='relu'),
        layers.Conv2D(64, 3, activation='relu'),
        layers.MaxPooling2D(),
        layers.Dropout(0.25),
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(num_labels)
    ])
    return model

def train_model(data_dir, seed=42):
    set_seed(seed)
    data_dir = pathlib.Path(data_dir)

    if not data_dir.exists():
        raise FileNotFoundError(f"The directory {data_dir} does not exist.")

    audio_length, sample_rate = get_audio_length(data_dir)
    total_files = count_audio_files(data_dir)

    if audio_length is None or sample_rate is None:
        raise FileNotFoundError("No audio files found in the directory.")
    if total_files == 0:
        raise FileNotFoundError("No audio files found in the directory.")

    # Load and preprocess the dataset
    train_ds, val_ds = tf.keras.utils.audio_dataset_from_directory(
        data_dir,
        batch_size=32,
        validation_split=0.2,
        seed=seed,
        output_sequence_length=audio_length,
        subset='both'
    )
    label_names = np.array(train_ds.class_names)
    train_ds = preprocess_dataset(train_ds.map(lambda audio, label: (tf.squeeze(audio, axis=-1), label), tf.data.AUTOTUNE))
    val_ds = preprocess_dataset(val_ds.map(lambda audio, label: (tf.squeeze(audio, axis=-1), label), tf.data.AUTOTUNE))

    # Split the validation set into validation and test sets
    test_ds = val_ds.shard(num_shards=2, index=0)
    val_ds = val_ds.shard(num_shards=2, index=1)

    input_shape = next(iter(train_ds))[0].shape[1:]
    num_labels = len(label_names)

    # Build and compile the model
    model = build_model(input_shape, num_labels)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
        metrics=['accuracy']
    )

    # Train the model
    EPOCHS = 30
    history = model.fit(
        train_ds.cache().shuffle(10000).prefetch(tf.data.AUTOTUNE),
        validation_data=val_ds.cache().prefetch(tf.data.AUTOTUNE),
        epochs=EPOCHS,
        callbacks=[tf.keras.callbacks.EarlyStopping(verbose=1, patience=2)]
    )
    metrics = history.history
    plt.figure(figsize=(16,6))
    plt.subplot(1,2,1)
    plt.plot(history.epoch, metrics['loss'], metrics['val_loss'])
    plt.legend(['loss', 'val_loss'])
    plt.ylim([0, max(plt.ylim())])
    plt.xlabel('Epoch')
    plt.ylabel('Loss [CrossEntropy]')

    plt.subplot(1,2,2)
    plt.plot(history.epoch, 100*np.array(metrics['accuracy']), 100*np.array(metrics['val_accuracy']))
    plt.legend(['accuracy', 'val_accuracy'])
    plt.ylim([0, 100])
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy [%]')
    # Evaluate the model
    test_results = model.evaluate(test_ds, return_dict=True)
    print(f"Test results: {test_results}")

    test_ds = test_ds.cache().prefetch(tf.data.AUTOTUNE)
    y_pred = model.predict(test_ds)
    y_pred = tf.argmax(y_pred, axis=1)

    y_true = tf.concat(list(test_ds.map(lambda s,lab: lab)), axis=0)

    confusion_mtx = tf.math.confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(10, 8))
    sns.heatmap(confusion_mtx,
                xticklabels=label_names,
                yticklabels=label_names,
                annot=True, fmt='g')
    plt.xlabel('Prediction')
    plt.ylabel('Label')
    plt.show()
    class ExportModel(tf.Module):
        def __init__(self, model):
            self.model = model

            # Accept either a string-filename or a batch of waveforms.
            # YOu could add additional signatures for a single wave, or a ragged-batch.
            self.__call__.get_concrete_function(
                x=tf.TensorSpec(shape=(), dtype=tf.string))
            self.__call__.get_concrete_function(
                x=tf.TensorSpec(shape=[None, 16000], dtype=tf.float32))


        @tf.function
        def __call__(self, x):
            # If they pass a string, load the file and decode it.
            if x.dtype == tf.string:
                x = tf.io.read_file(x)
                x, _ = tf.audio.decode_wav(x, desired_channels=1, desired_samples=16000,)
                x = tf.squeeze(x, axis=-1)
                x = x[tf.newaxis, :]

            x = get_spectrogram(x)
            result = self.model(x, training=False)

            class_ids = tf.argmax(result, axis=-1)
            class_names = tf.gather(label_names, class_ids)
            return {'predictions':result,
                    'class_ids': class_ids,
                    'class_names': class_names}

    export_model = ExportModel(model)
    return export_model

# Example usage
# model = train_model('path/to/your/dataset')

#%%
