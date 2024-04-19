from time import sleep
from decimal import Decimal
from di2008 import Di2008, AnalogPort, RatePort
import os
import pandas as pd
from datetime import datetime

# import the dataq connection/initialization module
# from dataq_init import DataqSingleton


class DataqTrainHandler:
    # Defining the constants
    CLOCK_SPEED = 1 / 200
    STOP_TIME = 5
    DIRECTORY_PATH = r"C:\Users\aryan\OneDrive\Documents\Dataspell\AI_sensor\Data\Train_data\Training_data_excel_files"

    def __init__(self, channel, load_type, deformation):
        self.channel = channel
        self.load_type = load_type
        self.deformation = deformation
        # self.daq = DataqSingleton.get_instance()

    def read_data(self):
        daq = Di2008()
        analog_channel = AnalogPort(self.channel, analog_range=Decimal('5.0'))
        rate = RatePort(5000)
        daq.create_scan_list([analog_channel, rate])
        daq.start()
        voltage = []
        time = []
        timer = 0
        while timer < self.STOP_TIME:
            if analog_channel.value is None:
                sleep(0.1)
            elif analog_channel.value is not None:
                voltage.append(analog_channel.value)
                time.append(timer)
                timer += self.CLOCK_SPEED
                sleep(self.CLOCK_SPEED)
        daq.stop()
        return voltage, time

    def generate_csv_file_path(self):
        current_datetime = datetime.now().strftime("_%Y_%m_%d_%H-%M-%S")
        file_name = f"train_data_Channel-{self.channel}_{current_datetime}.csv"
        file_path = os.path.join(self.DIRECTORY_PATH, file_name)
        return file_path

    def write_csv(self):
        voltages, times = self.read_data()
        df = pd.DataFrame(columns=["Time", "Voltage"])
        df.loc[0] = [self.load_type, self.deformation]

        for t, v in zip(times, voltages):
            df.loc[len(df)] = [t, v]

        # write to csv
        file_path = self.generate_csv_file_path()
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        df.to_csv(file_path, index=False)

#%%
