import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton,
                             QVBoxLayout, QWidget, QLabel, QComboBox, QLineEdit, QSpinBox)

# Backend files
# Dataq read for training
from dataq_read import DataqTrainHandler

class TrainDialog(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setGeometry(300, 300, 800, 200)
        layout = QVBoxLayout()  # vertical layout for the dialog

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
        self.channelSpinBox.setRange(1,8)
        layout.addWidget(self.channelLabel)
        layout.addWidget(self.channelSpinBox)

        # submit Button
        self.submitButton = QPushButton("Submit")
        self.submitButton.clicked.connect(self.onSubmit)  # connection button click to onSubmit method
        layout.addWidget(self.submitButton)

        self.setLayout(layout) # set the layout for the dialog

    def onSubmit(self):
        load_type = self.loadTypeComboBox.currentText()  # string
        deformation = self.deformationLineEdit.text()  # string captures input as text
        channel = self.channelSpinBox.value() # int
        Handler = DataqTrainHandler(channel, load_type, deformation)
        Handler.write_csv()
        # Debugging with print statements
        print(f"Load Type: {load_type}, Type: {type(load_type)}")
        print(f"Deformation: {deformation}, Type: {type(deformation)}")
        print(f"Channel: {channel}, Type: {type(channel)}")

        self.close()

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
        self.initUI()

    def initUI(self):
        self.setWindowTitle("AI Sensor")

        self.setGeometry(100, 100, 800, 200)  # window position and size

    def onTrainButtonClicked(self):
        self.trainDialog = TrainDialog()
        self.trainDialog.show()

    def onTestButtonClicked(self):
        pass

def main():
    app = QApplication(sys.argv)  # create an application object
    mainWindow = MainWindow()
    mainWindow.show()
    sys.exit(app.exec_()) # start the application's main loop

if __name__ == "__main__":
    main()




#%%

#
#%%

#%%
