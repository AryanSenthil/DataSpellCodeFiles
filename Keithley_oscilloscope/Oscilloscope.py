import pyvisa
from enum import Enum
import numpy as np
import matplotlib.pyplot as plt
import time

class Oscilloscope():

    class TriggerType(Enum):
        Edge = "EDG"
        Logic = "LOG"
        PulseWidth = "PULS"
        Bus = "BUS"
        Video = "VID"

    class TriggerMode(Enum):
        Normal = "NORM"
        Automatic = "AUTO"

    class AcquisitionMode(Enum):
        Peak = "PEAK"
        Sample = "SAM"
        HighResolution = "HIR"


    def __init__(self, oscilloscopehardcoded):
        self.inst = None

        rm = pyvisa.ResourceManager()
        self.inst = rm.open_resource(oscilloscopehardcoded)
        if (self.inst == None):
            print("Can't connect to the oscilloscope")
            exit()

        self.defaultSetup()
        self.setupAcquisitionParameters()

    def defaultSetup(self):
        self.inst.write("DEFaultsetup")

    def setupAcquisitionParameters(self):

        self.inst.write("DATa:SOUrce CH1")
        self.inst.write("DATa:STARt 1")
        self.inst.write("DATa:STOP 5000")
        self.inst.write("DATa:ENCd ASCIi")
        self.inst.write("DATa:WIDth 1")
        self.inst.write("HOR:POS 0")
        self.inst.write("HEADer 1")
        self.inst.write("VERBose 1")

        # # This will make sure all the commands above have run
        while True:
            if self.inst.query("VERBOSE?")[-2] == "1": # the last char is not the number
                break

        wfmOut = self.inst.query("WFMOutpre?")
        wfmOut = wfmOut.strip(":").strip("\n").split(";")
        for param in wfmOut:
            if "YMULT" in param:
                self.ymult = float(param.split(" ")[1])
            elif "XINCR" in param:
                self.xincr = float(param.split(" ")[1])
            elif "NR_PT" in param:
                self.nr_pt = float(param.split(" ")[1])
            elif "XZERO" in param:
                self.xzero = float(param.split(" ")[1])
            elif "YZERO" in param:
                self.yzero = float(param.split(" ")[1])
        """
        For example, the voltage-time series data sent is neither voltage or time.
         It sends stuff like {64,23,43} and you have to use the YMULt=4.000E-3 parameter to multiply 
         that array of data to get the actual voltages which are {0.256V, 0.092V, 0.172V}.
         """
        """"For the timing information, you will get stuff like
            NR_PT 100
            XUNIT "s"
            XINCR 400.0000E-9
            XZERO -2.0000E-3
            So you have to do 100 points * 4e-9s time increment = 400ns of data. 
            With the data actually starting at -2ms before the trigger."""


    def setTrigger(self, type: TriggerType, channelNumber, voltage: str, mode: TriggerMode,
                   holdoff:str, acquisitionMode: AcquisitionMode):
        self.inst.write("TRIG:A:TYPE " + type.value)
        self.inst.write("TRIGger:A:EDGE:SOUrce CH" + str(channelNumber))
        self.inst.write("TRIG:A:LEV:CH" + str(channelNumber) + " " + voltage)
        self.inst.write("TRIG:A:MOD " + mode.value)
        self.inst.write("TRIG:A:HOLD:TIM " + holdoff)

        self.inst.write("ACQ:MOD " + acquisitionMode.value)

    def getWaveForm(self, channelNumber):
        self.inst.write("DATa:SOUrce CH" + str(channelNumber))

        curve = [float(s) for s in self.inst.query("CURVE?").strip(":CURVE ").strip("\n").split(",")]

        time = np.linspace(0, (self.xincr * self.nr_pt), int(self.nr_pt)) + self.xzero

        Voltage = np.array(curve)*self.ymult + self.yzero

        return time, Voltage

    def close(self):
        self.inst.close()


oscilloscope = Oscilloscope("USB0::0x0699::0x052C::B025760::INSTR")
oscilloscope.getWaveForm(1)

plt.ion()  # Enable interactive mode
figure, ax = plt.subplots()
start_time = time.time()
while time.time() - start_time < 10:
    t, V = oscilloscope.getWaveForm(1)
    ax.clear()  # Clear previous data
    ax.plot(t, V)
    plt.draw()
    plt.pause(0.1)# Pause briefly to allow the plot to update

plt.ioff()


















