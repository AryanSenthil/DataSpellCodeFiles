from PyQt5.QtWidgets import (QWidget, QApplication, QMainWindow, QPushButton, QCheckBox ,QGroupBox, QLabel,
                             QFrame, QComboBox, QLineEdit, QSlider, QProgressBar, QVBoxLayout, QHBoxLayout)
from PyQt5.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Button Definitions
        self.trainbutton = QPushButton("Train", self)
        self.trainbutton.setGeometry(28, 48, 301, 59)

        self.testbutton = QPushButton("Test", self)
        self.testbutton.setGeometry(28, 132, 301, 59)

        self.updatemodelbutton = QPushButton("Update Model", self)
        self.updatemodelbutton.setGeometry(28, 213, 301, 59)

        self.connectdataqbutton = QPushButton("Connect DATAQ", self)
        self.connectdataqbutton.setGeometry(12, 318, 339, 64)

        self.roundButtonforstart = QPushButton("+", self)
        self.roundButtonforstart.setGeometry(791, 1006, 162, 59)

        # GroupBox Definition
        self.groupbox = QGroupBox(self)
        self.groupbox.setGeometry(8, 8, 343, 291)

        # Label Definitions
        self.dataqstatuslabel = QLabel("Status Label", self)
        self.dataqstatuslabel.setGeometry(28, 400, 239, 36)

        # Create QLabel and QCheckBox widgets for Channel 1
        self.channel1 = QLabel("Channel 1", self)
        self.channel1.setGeometry(28, 457, 164, 57)

        self.switch1 = QCheckBox(self)
        self.switch1.setGeometry(216, 457, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 2
        self.channel2 = QLabel("Channel 2", self)
        self.channel2.setGeometry(28, 503, 164, 57)

        self.switch2 = QCheckBox(self)
        self.switch2.setGeometry(216, 503, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 3
        self.channel3 = QLabel("Channel 3", self)
        self.channel3.setGeometry(28, 549, 164, 57)

        self.switch3 = QCheckBox(self)
        self.switch3.setGeometry(216, 549, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 4
        self.channel4 = QLabel("Channel 4", self)
        self.channel4.setGeometry(28, 595, 164, 57)

        self.switch4 = QCheckBox(self)
        self.switch4.setGeometry(216, 595, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 5
        self.channel5 = QLabel("Channel 5", self)
        self.channel5.setGeometry(28, 637, 164, 57)

        self.switch5 = QCheckBox(self)
        self.switch5.setGeometry(216, 637, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 6
        self.channel6 = QLabel("Channel 6", self)
        self.channel6.setGeometry(28, 683, 164, 57)

        self.switch6 = QCheckBox(self)
        self.switch6.setGeometry(216, 683, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 7
        self.channel7 = QLabel("Channel 7", self)
        self.channel7.setGeometry(28, 729, 164, 57)

        self.switch7 = QCheckBox(self)
        self.switch7.setGeometry(216, 729, 164, 57)

        # Create QLabel and QCheckBox widgets for Channel 8
        self.channel8 = QLabel("Channel 8", self)
        self.channel8.setGeometry(28, 775, 164, 57)

        self.switch8 = QCheckBox(self)
        self.switch8.setGeometry(216, 775, 164, 57)

        # Frame Definition
        self.frame = QFrame(self)
        self.frame.setGeometry(10, 305, 341, 539)

        # ComboBox Definition
        self.loadtypelabel = QLabel("Load Type:", self)
        self.loadtypelabel.setGeometry(372, 40, 274, 37)  # Adjust the position and size
        self.loadtypecombobox = QComboBox(self)
        self.loadtypecombobox.addItems(["Point", "Uniform", "None"])
        self.loadtypecombobox.setGeometry(372, 83, 334, 51)

        # TextField Definition
        self.deformationlabel = QLabel("Deformation:", self)
        self.deformationlabel.setGeometry(372, 190, 274, 37)  # Adjust the position and size
        self.deformationtextfieldinput = QLineEdit(self)
        self.deformationtextfieldinput.setGeometry(373, 247, 333, 52)

        # Slider Definition
        self.channellabel = QLabel("DATAQ channel:", self)
        self.channellabel.setGeometry(372, 345, 274, 37)  # Adjust the position and size
        self.channelslider = QSlider(Qt.Horizontal, self)
        self.channelslider.setGeometry(372, 395, 334, 40)

        # ProgressBar Definition
        self.progressBar = QProgressBar(self)
        self.progressBar.setGeometry(1004, 1006, 852, 59)

#%%
