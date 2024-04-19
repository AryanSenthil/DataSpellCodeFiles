""""
    For dataq_read.py the constants are defined here:
    - Clockspeed = clock speed of data acquisition
    - Data Acquisition Time = total time of data acquisition for each iteration
    - directory_training = this directory is where all the training data is stored
        in the format ( [0,0] - deformation in mm and [0,1] - type of load , and then time , Voltage)
                        0	None
                        0	-0.010986328
                        0.005	-0.010986328
                        0.01	-0.006103516
    - RatePort - needed for DI2008
"""

Clockspeed = 0.05 # 200 Hz clock speed for two or more channels (trying to keep constant with test config)
Data_Acquisition_time = 10
directory_training = r"C:\Users\aryan\OneDrive\Documents\Flexo_App\DATA\TRAIN\FROM_DATAQ"
rate_port_dataq = 5000
#%%

#%%
