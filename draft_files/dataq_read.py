from time import sleep
from decimal import Decimal
from di2008 import Di2008, AnalogPort, RatePort
import os
import pandas as pd
from datetime import datetime

from constants import Clockspeed, Data_Acquisition_time, directory_training, rate_port_dataq



class DataqDeviceSingleton:
    _instance = None
    # instance explanation below
    """The use of single or double underscores for the `instance` variable in a singleton pattern in Python is a matter
     of convention and encapsulation, not a strict requirement of the pattern itself.

    1. **Single Underscore (`_instance`)**: This is a convention used for "protected" members of a class. It signals 
    that this attribute is intended for internal use within the class or subclasses, but it's more of a convention
     than a strict rule. Python does not enforce any access restrictions based on a single underscore.

    2. **Double Underscore (`__instance`)**: This invokes a feature called name mangling. When you prefix an 
    attribute name with double underscores, Python will mangle the name of the variable. This means it is renamed 
    within the context of the class to `_ClassName__attributeName`. This is closer to a "private" attribute, 
    making it harder (but not impossible) to access from outside the class.

    In the context of a singleton pattern, either can be used based on your preference for encapsulation:

    - Use a single underscore if you want to signify that `instance` shouldn't be accessed directly, but you don't 
    need the name mangling behavior.
    - Use a double underscore if you want the stronger encapsulation provided by name mangling.

    The important part of the singleton pattern is ensuring that only one instance of the class can be created, 
    and whether you use a single or double underscore is more about how you want to manage access to the instance 
    variable within your application's architecture.
    """

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = Di2008()
        return cls._instance


class DataqTrainHandler:
    # Defining the constants
    CLOCK_SPEED = Clockspeed
    STOP_TIME = Data_Acquisition_time
    DIRECTORY_PATH = directory_training

    def __init__(self, channel, load_type, deformation):
        self.channel = channel
        self.load_type = load_type
        self.deformation = deformation
        # self.daq = DataqSingleton.get_instance()

    def read_data(self):
        daq = DataqDeviceSingleton.get_instance()
        analog_channel = AnalogPort(self.channel, analog_range=Decimal('5.0'))
        rate = RatePort(rate_port_dataq)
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
        df.loc[0] = [self.deformation, self.load_type]

        for t, v in zip(times, voltages):
            df.loc[len(df)] = [t, v]

        # write to csv
        file_path = self.generate_csv_file_path()
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        df.to_csv(file_path, index=False, header=False)


# %%

# %%
