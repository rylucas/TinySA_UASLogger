import pyvisa
import time
from datetime import datetime
import numpy as np
import scipy.io as sio
rm = pyvisa.ResourceManager()
rm.list_resources()

# Open FieldFox Spectrum Analyzer
instSA  = rm.open_resource('USB0::0x2A8D::0x5C18::MY61273086::0::INSTR')
print(instSA.query("*IDN?"))

def Set_SA_Parameters(Start_Freq, Stop_Freq, Ref_Level, Trace_type):
    # Start Freq
    instSA.write("FREQ:START " + Start_Freq)
    # Stop Freq
    instSA.write("FREQ:STOP " + Stop_Freq)
    # Reference Level
    instSA.write("DISP:WIND:TRAC:Y:SCAL:RLEV " + Ref_Level)
    # Trace Type
    instSA.write("TRACe1:TYPE " + Trace_type)
    # RBW
    instSA.write("INIT:REST")

def MultipleScan_DataCapture(File_Name, FreqArray, FreqStart, FreqStop, Scans):
    ## Spectrum Analyzer
    # Set CSV style Data
    instSA.write(":FORM ASC") 

    # Requesting Number of Points
    instSA.write("SWE:POIN?")
    NumbPoints = int(instSA.read())

    Ampmatrix = np.zeros((Scans, NumbPoints))  # Proper 2D array

    print("Currently collcting data...")
    for i in range(Scans):
        instSA.write(":INIT:REST")
        instSA.write(":TRAC:DATA?")
        AmpString = instSA.read()

        # Convert CSV string to float array
        AmpArray = np.array([float(x) for x in AmpString.split(',') if x])
        Ampmatrix[i, :] = AmpArray

    Ampmatrix = np.array(Ampmatrix)   

    # Get the current date and time
    current_datetime = datetime.now()
    formatted_datetime = current_datetime.strftime("%Y_%m_%d_%H_%M_%S")

    # Save to .npy
    np.save("C:/Users/rylucas/Documents/Data/STP/RF_Environment_Data/" + File_Name + "_" + formatted_datetime + "_amp.npy", Ampmatrix)
    np.save("C:/Users/rylucas/Documents/Data/STP/RF_Environment_Data/" + File_Name + "_" + formatted_datetime + "_freq.npy", FreqArray)

    # Save to .mat
    sio.savemat("C:/Users/rylucas/Documents/Data/STP/RF_Environment_Data/" + File_Name+ "_" + formatted_datetime + ".mat", {
        'Amplitude': Ampmatrix,
        'Frequency': FreqArray,
        'FreqStart': FreqStart,
        'FreqStop': FreqStop,
        'NumbPoints': NumbPoints
    })
    print(f"Data saved as {File_Name}_amp.npy, {File_Name}_freq.npy and {File_Name}.mat")

def SingleScan_DataCapture(File_Name, TimeToTest, FreqArray, FreqStart, FreqStop):
    ## Spectrum Analyzer
    # Set CSV style Data
    instSA.write(":FORM ASC") 

    # Requesting Number of Points
    instSA.write("SWE:POIN?")
    NumbPoints = int(instSA.read())
    instSA.write(":INIT:REST")

    # Waiting for siganls to build up
    time.sleep(TimeToTest)
    instSA.write(":TRAC:DATA?")
    AmpArray = instSA.read()

    # Get the current date and time
    current_datetime = datetime.now()
    formatted_datetime = current_datetime.strftime("%Y_%m_%d_%H_%M_%S")
    print("Currently collcting data...")
    # Save to .npy
    np.save("C:/Users/rylucas/Documents/Data/STP/RF_Environment_Data/" + File_Name + "_" + formatted_datetime + "_amp.npy", AmpArray)
    np.save("C:/Users/rylucas/Documents/Data/STP/RF_Environment_Data/" + File_Name + "_" + formatted_datetime + "_freq.npy", FreqArray)

    # Save to .mat
    sio.savemat("C:/Users/rylucas/Documents/Data/STP/RF_Environment_Data/" + File_Name+ "_" + formatted_datetime + ".mat", {
        'Amplitude': AmpArray,
        'Frequency': FreqArray,
        'FreqStart': FreqStart,
        'FreqStop': FreqStop,
        'NumbPoints': NumbPoints
    })
    print(f"Data saved as {File_Name}_amp.npy, {File_Name}_freq.npy and {File_Name}.mat")

def Make_Freq_Array():
    #Requesting Number of Points
    instSA.write("SWE:POIN?")
    NumbPoints = int(instSA.read())
    #Requesting Start and Stop Freq.
    instSA.write("FREQ:STAR?")
    FreqStart = float(instSA.read())
    instSA.write("FREQ:STOP?")
    FreqStop = float(instSA.read())

    ## Data Stuff
    #Calculating Freq Array
    FreqIncr = (FreqStop-FreqStart)/NumbPoints
    FreqArray = np.zeros(NumbPoints)
    Freq_Data = ""
    for i in range(NumbPoints):
        if i == 0:
            FreqArray[i] = FreqStart
        else:
            FreqArray[i] = FreqArray[i-1] + FreqIncr
    for j in range(NumbPoints):
        Freq_Data = Freq_Data + str(FreqArray[j]) + ","

    return Freq_Data

def RF_Environment_Characterization(ExperimentName, TimeToTest, Scans, StartFreq_Numb, StopFreq_Numb):
    ## Max Hold or Peak Power in 2.4 GHz Band Test
    #Setting Spectrum Analyzer Test Parameters
    Ref_Level_str = "-30"
    Start_Freq_str = str(StartFreq_Numb) + " GHZ"
    Stop_Freq_str = str(StopFreq_Numb) + " GHZ"
    Trace_Type = "MAXH" # OPTIONS: Clear Write "CLRW", Min Hold "MINH", Max Hold "MAXH"

    # Function to call to set instrument parameters
    Set_SA_Parameters(Start_Freq_str, Stop_Freq_str, Ref_Level_str, Trace_Type)

    Freq_Data = Make_Freq_Array()

    File_Name = "PeakPowerTest_" + ExperimentName

    # Function to call to capture data
    SingleScan_DataCapture(File_Name, TimeToTest, Freq_Data, Start_Freq_str, Stop_Freq_str)

    # Clear Write or continous scanning in 2.4 GHz Band Test
    #Setting Spectrum Analyzer Test Parameters
    Ref_Level_str = "-30"
    Start_Freq_str = str(StartFreq_Numb) + " GHZ"
    Stop_Freq_str = str(StopFreq_Numb) + " GHZ"
    Trace_Type = "CLRW" # OPTIONS: Clear Write "CLRW", Min Hold "MINH", Max Hold "MAXH"

    File_Name = "ScanningTest_" + ExperimentName
    # Function to call to set instrument parameters
    Set_SA_Parameters(Start_Freq_str, Stop_Freq_str, Ref_Level_str, Trace_Type)
    Freq_Data = Make_Freq_Array()

    # Function to call to capture data
    MultipleScan_DataCapture(File_Name, Freq_Data, StartFreq_Numb, StopFreq_Numb, Scans)


# Experiment Name
ExperimentName = "StillwaterDowntownOffice"
# Time in sec
TimeToTest = 5
# Scans to make
Scans = 200
# Start Frequency in GHz
Start_Freq = .900
Stop_Freq = .930
RF_Environment_Characterization(ExperimentName, TimeToTest, Scans, Start_Freq, Stop_Freq)

# Close the instruments connections
instSA.close()

