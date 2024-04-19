import traceback
from Keithley_oscilloscope.Oscilloscope import Oscilloscope
import numpy as np
from time import sleep

oscilloscope = Oscilloscope("USB0::0x0699::0x052C::B025760::INSTR")

oscilloscope.getWaveForm(1)


