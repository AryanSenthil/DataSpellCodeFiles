import os.path as osp
import pandas as pd
import sys
import configparser as cp

import importlib.resources as pkgr
import pyvisa
from PyQt5 import QtCore, QtGui, QtWidgets, uic
import numpy as np

# Local imports
from frontend.pyqt_labutils import LedIndicator, SettingsWidget
from frontend.pyqtplot_canvas import SweepDataPlot
from frontend.config.main import CONF

# Configurations and Settings import
from ConfigurationsSettings.config import DataAcquisitionSettings

MAIN_UI_PATH = pkgr.files("frontend").joinpath("main.ui")

class SMUSettingsWidget(SettingsWidget):

    SENSE_LOCAL = 0
    SENSE_REMOTE = 1

    def __init__(self, smu_name):
        super().__init__()

        self.smu_name = smu_name

        self.sense_type = self.addSelectionField(
            "Sense type:", ["local (2-wire)", "remote (4-wire)"]
        )
        self.limit_i = self.addDoubleField("Current limit:", 0.1, "A", limits=[0, 100])
        self.limit_v = self.addDoubleField("Voltage limit:", 200, "V", limits=[0, 200])
        self.high_c = self.addCheckBox("High capacitance mode", checked=False)

        self.load_defaults()

    def load_defaults(self):

        if self.smu_name != "--":

            try:
                sense_mode = CONF.get(self.smu_name, "sense")

                if sense_mode == "SENSE_LOCAL":
                    self.sense_type.setCurrentIndex(self.SENSE_LOCAL)
                elif sense_mode == "SENSE_REMOTE":
                    self.sense_type.setCurrentIndex(self.SENSE_REMOTE)

                self.limit_i.setValue(CONF.get(self.smu_name, "limiti"))
                self.limit_v.setValue(CONF.get(self.smu_name, "limitv"))
                self.high_c.setChecked(CONF.get(self.smu_name, "highc"))
            except cp.NoSectionError:
                pass

    def save_defaults(self):

        if self.smu_name != "--":

            if self.sense_type.currentIndex() == self.SENSE_LOCAL:
                CONF.set(self.smu_name, "sense", "SENSE_LOCAL")
            elif self.sense_type.currentIndex() == self.SENSE_REMOTE:
                CONF.set(self.smu_name, "sense", "SENSE_REMOTE")

            CONF.set(self.smu_name, "limiti", self.limit_i.value())
            CONF.set(self.smu_name, "limitv", self.limit_v.value())
            CONF.set(self.smu_name, "highc", self.high_c.isChecked())


class SweepSettingsWidget(SettingsWidget):
    def __init__(self, keithley):
        super().__init__()

        self.keithley = keithley
        self.smu_list = ["smu1", "smu2", "smu3"]

        self.t_int = self.addDoubleField("Integration time:", 0.1, "s", [0.000016, 0.5])
        self.t_settling = self.addDoubleField(
            "Settling time (auto = -1):", -1, "s", [-1, 100]
        )
        self.sweep_type = self.addSelectionField(
            "Sweep type:", ["Continuous", "Pulsed"]
        )
        self.smu_gate = self.addSelectionField("Gate SMU:", self.smu_list, 0)
        self.smu_drain = self.addSelectionField("Drain SMU:", self.smu_list, 1)

        self.load_defaults()

        self.smu_gate.currentIndexChanged.connect(self.on_smu_gate_changed)
        self.smu_drain.currentIndexChanged.connect(self.on_smu_drain_changed)

    def update_smu_list(self):

        self.smu_list = ["smu1", "smu2", "smu3"]

        self.smu_gate.clear()
        self.smu_drain.clear()

        self.smu_gate.addItems(self.smu_list)
        self.smu_drain.addItems(self.smu_list)

        self.smu_gate.setCurrentIndex(0)
        self.smu_drain.setCurrentIndex(1)

    def load_defaults(self):

        self.t_int.setValue(CONF.get("Sweep", "tInt"))
        self.t_settling.setValue(CONF.get("Sweep", "delay"))
        self.sweep_type.setCurrentIndex(int(CONF.get("Sweep", "pulsed")))
        self.smu_gate.setCurrentText(CONF.get("Sweep", "gate"))
        self.smu_drain.setCurrentText(CONF.get("Sweep", "drain"))

    def save_defaults(self):
        CONF.set("Sweep", "tInt", self.t_int.value())
        CONF.set("Sweep", "delay", self.t_settling.value())
        CONF.set("Sweep", "gate", self.smu_gate.currentText())
        CONF.set("Sweep", "drain", self.smu_drain.currentText())

    @QtCore.pyqtSlot(int)
    def on_smu_gate_changed(self, int_smu):
        """Triggered when the user selects a different gate SMU. """

        if int_smu == 0 and len(self.smu_list) < 3:
            self.smu_drain.setCurrentIndex(1)
        elif int_smu == 1 and len(self.smu_list) < 3:
            self.smu_drain.setCurrentIndex(0)

    @QtCore.pyqtSlot(int)
    def on_smu_drain_changed(self, int_smu):
        """Triggered when the user selects a different drain SMU. """

        if int_smu == 0 and len(self.smu_list) < 3:
            self.smu_gate.setCurrentIndex(1)
        elif int_smu == 1 and len(self.smu_list) < 3:
            self.smu_gate.setCurrentIndex(0)


class TrainSettingsWidget(SettingsWidget):
    def __init__(self):
        super().__init__()

        self.loadtype = self.addSelectionField("Load Type", DataAcquisitionSettings.loadtype_options)
        self.deformation = self.addDoubleField("Deformation", 0.0, "mm")
        self.acquisitionmode = self.addSelectionField("Acquisition Mode",
                                                      DataAcquisitionSettings.acquisitionmode_options)
        self.vd_list = self.addListField("Drain voltages", [-5, -60]) # change these
        self.vd_list.setAcceptedStrings(["trailing"])

        self.load_defaults()

    def load_defaults(self):
        self.loadtype.setCurrentText(CONF.get("Sweep", "load_type"))
        self.deformation.setValue(CONF.get("Sweep", "deformation"))
        self.acquisitionmode.setCurrentText(CONF.get("Sweep", "acquisition_mode"))
        self.vd_list.setValue(CONF.get("Sweep", "VdList"))

    def save_defaults(self):
        CONF.set("Sweep", "load_type", self.loadtype.currentText())
        CONF.set("Sweep", "deformation", self.deformation.value())
        CONF.set("Sweep", "acquisition_mode", self.acquisitionmode.currentText())
        CONF.set("Sweep", "VdList", self.vd_list.value())




class FrontendApp(QtWidgets.QMainWindow):
    QUIT_ON_CLOSE = True

    def __init__(self):
        super().__init__()
        uic.loadUi(MAIN_UI_PATH, self)



        # this is the training data
        self.train_data = None

        # Training data widget
        self.train_settings = TrainSettingsWidget()
        self.tabWidgetSweeps.widget(0).layout().addWidget(self.train_settings)



        # Create the plot widget
        self.canvas = SweepDataPlot()
        self.gridLayout2.addWidget(self.canvas)

        # create LED indicator
        self.led = LedIndicator(self)
        self.statusBar.addPermanentWidget(self.led)
        self.led.setChecked(False)

        self.connect_ui_callbacks()


        self.restore_geometry()

    # ==========================================================================================
    # GUI setup
    # ==========================================================================================

    def restore_geometry(self):
        # x = CONF.get("Window", "x")
        # y = CONF.get("Window", "y")
        # w = CONF.get("Window", "width")
        # h = CONF.get("Window", "height")
        self.setGeometry(100, 200, 3500, 2000)

    def connect_ui_callbacks(self):
        self.pushButtonRun.clicked.connect(self.on_sweep_clicked)


    # ==========================================================================================
    # Measurement Callbacks
    # ==========================================================================================

    @QtCore.pyqtSlot()
    def on_sweep_clicked(self):
        print("connected")
        params = dict()

        if self.tabWidgetSweeps.currentIndex() == 0:
            self.statusBar.showMessage("        Recording Training Data")

            # Getting the data from the GUI
            params["Acquisition_type"] = "Training"
            params["Load_type"] = self.train_settings.loadtype.currentText()
            params["Deformation"] = self.train_settings.deformation.value()
            params["Acquisition_mode"] = self.train_settings.acquisitionmode.currentText()
            print(params)
        else:
            return

    # ==========================================================================================
    # Interface Callbacks
    # ==========================================================================================
    # @QtCore.pyqtSlot()
    # def on_connect_clicked(self):
    #










def run():
    app = QtWidgets.QApplication(sys.argv)
    win = FrontendApp()
    win.show()
    app.exec()

run()







#%%
