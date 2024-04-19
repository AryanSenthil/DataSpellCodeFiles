import sys
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QLineEdit, QPushButton, QMessageBox, QVBoxLayout, \
    QHBoxLayout, QGridLayout, QComboBox, QMainWindow, QSpinBox
from datetime import datetime
import os
import sys

# Backend files
# Dataq read for training
from draft_files.dataq_read import DataqTrainHandler, DataqDeviceSingleton

class SuppressOutput:
    def __enter__(self):
        self._original_stdout = sys.stdout
        self._original_stderr = sys.stderr
        sys.stdout = open(os.devnull, 'w')
        sys.stderr = open(os.devnull, 'w')

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout.close()
        sys.stderr.close()
        sys.stdout = self._original_stdout
        sys.stderr = self._original_stderr
class TrainDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setGeometry(300, 300, 800, 200)
        layout = QVBoxLayout()  # vertical layout for the dialog

        # DATAQ Connect Button
        self.connectButton = QPushButton("Connect DATAQ", self)
        self.connectButton.clicked.connect(self.onConnect)
        layout.addWidget(self.connectButton)

        # DATAQ status indicator
        self.statusLabel = QLabel("NOT CONNECTED")
        self.statusLabel.setStyleSheet("QLabel { background-color : red; color : white; }")
        layout.addWidget(self.statusLabel)

        # Load Type Dropdown
        self.loadTypeLabel = QLabel("Load Type:")
        self.loadTypeComboBox = QComboBox()
        self.loadTypeComboBox.addItems(["Point", "Uniform", "None"])  # add items to the dropdown
        layout.addWidget(self.loadTypeLabel)
        layout.addWidget(self.loadTypeComboBox)

        # Deformation Input Field
        self.deformationLabel = QLabel("Deformation:")
        self.deformationLineEdit = QLineEdit()
        layout.addWidget(self.deformationLabel)
        layout.addWidget(self.deformationLineEdit)

        # Channel selection spin box
        self.channelLabel = QLabel("DATAQ Channel:")
        self.channelSpinBox = QSpinBox()
        self.channelSpinBox.setRange(1, 8)
        layout.addWidget(self.channelLabel)
        layout.addWidget(self.channelSpinBox)

        # File Path written
        self.filePathLabel = QLabel("File written: ")
        self.filePathLabel.setStyleSheet("QLabel { color :black; }")
        layout.addWidget(self.filePathLabel)

        # submit Button
        self.submitButton = QPushButton("Submit")
        self.submitButton.clicked.connect(self.onSubmit)  # connection button click to onSubmit method
        layout.addWidget(self.submitButton)

        self.setLayout(layout)  # set the layout for the dialog

    def onConnect(self):
        try:
            # Attempt to establish Connection
            daq_instance = DataqDeviceSingleton.get_instance()
            if daq_instance is not None:
                self.statusLabel.setText(f"Dataq connected at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                self.statusLabel.setStyleSheet("QLabel { background-color : green; color : white; }")
            else:
                self.statusLabel.setText("Connection failed")
                self.statusLabel.setStyleSheet("QLabel { background-color : red; color : white; }")

        except Exception as e:
            self.statusLabel.setText("Connection failed")
            self.statusLabel.setStyleSheet("QLabel { background-color : red; color : white; }")
            print(f"Connection error: {e}")


    def onSubmit(self):
        load_type = self.loadTypeComboBox.currentText()  # string
        deformation = self.deformationLineEdit.text()  # string captures input as text
        channel = self.channelSpinBox.value()  # int
        print(f"Load Type: {load_type}, Type: {type(load_type)}")
        print(f"Deformation: {deformation}, Type: {type(deformation)}")
        print(f"Channel: {channel}, Type: {type(channel)}")
        # Debugging with print statements
        # converting deformation from text to float
        try:
            deformation_value = float(deformation)
        except ValueError:
            print("Invalid deformation value")
            return
        with SuppressOutput():
            data_handler = DataqTrainHandler(channel=channel, load_type=load_type, deformation=deformation_value)
            try:
                data_handler.write_csv()
                file_path = data_handler.generate_csv_file_path()
                self.filePathLabel.setText(f"File written: {file_path}")  # Update the label
                self.filePathLabel.setStyleSheet("QLabel { color : black; }")
            except Exception as e:
                print(f"An error occurred: {e}")
                self.filePathLabel.setText("File write failed")
                self.filePathLabel.setStyleSheet("QLabel { color : red; }")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # Initialize Train button
        self.trainButton = QPushButton("Train", self)
        self.trainButton.move(50, 30)
        self.trainButton.clicked.connect(self.onTrainButtonClicked)
        # Initialize and position the 'Test' button
        self.testButton = QPushButton('Test', self)
        self.testButton.move(50, 70)
        self.testButton.clicked.connect(self.onTestButtonClicked)
        # initialize the update model button
        self.updatemodel = QPushButton("Update Model", self)
        self.updatemodel.move(100 , 30)
        self.updatemodel.clicked.connect(self.onUpdateModelClicked)
        self.initUI()

    def initUI(self):
        self.setWindowTitle("AI Sensor")
        self.setGeometry(100, 100, 800, 200)  # window position and size

    def onTrainButtonClicked(self):
        self.trainDialog = TrainDialog()
        self.trainDialog.show()

    def onTestButtonClicked(self):
        pass

    def onUpdateModelClicked(self):
        pass


def main():
    app = QApplication(sys.argv)  # create an application object
    mainwindow = MainWindow()
    mainwindow.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
# %%
