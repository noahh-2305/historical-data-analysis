# HistoricalDataFunctions
# Created by Noah Hickman

# this acts as the file that contains all needed functions for reading and writing the database files, plotting data, and adding databases if needed

# all the imported libraries you'll need
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statistics
import pickle
from fpdf import FPDF


# The Writepickle function serves to write new .pkl files (takes the Python objects and puts it in a serialized format, coverting lists, dictionaries, etc., into byte streams for easy storage)
# datasets, colors, labels are the actual lists/series to be written to a .pkl storage file
# ds_filename, cs_filename, and ls_filename are the filenames to be written to, as they depend on the database in question (databases are separated into different .pkl files)
def writepickle(datasets,labels,ds_filename,ls_filename):
    with open(ds_filename, 'wb') as file:
        pickle.dump(datasets,file)
    #with open(cs_filename, 'wb') as file:
        #pickle.dump(colors,file)
    with open(ls_filename, 'wb') as file:
        pickle.dump(labels,file)
    print("New .pkl files have been written.")

# The Readpickle function serves to read the .pkl files that are used for database storage 
# ds_filename, cs_filename, and ls_filename are the same as above
def readpickle(ds_filename,ls_filename):
    with open(ds_filename, 'rb') as file:
        datasets = pickle.load(file)
    #with open(cs_filename, 'rb') as file:
        #colors = pickle.load(file)
    with open(ls_filename, 'rb') as file:
        labels = pickle.load(file)
    print(".pkl files have been read.")
    return datasets,labels

datasets, labels = [],[] # this sets these 3 lists to be empty at the start of the program, as they depend on the database chosen


# this is my reset code, for when I needed to hard code a reset to fix the database files
"""
datasets, labels = readpickle('datasets.pkl','labels.pkl')
labels = ['VHM2.01/17/25.P02.2.VGT','VHM6.11/21/24.P02.2.VGT', 'VHM7.01/24/25.R03.2.TC', 'VHM9.12/20/24.P02.2.VGT', 'VHM10.12/19/24.P02.2.VGT', 'VHM11.01/08/25.R02.2.TC']
#datasets, colors, labels = readpickle('MV2datasets.pkl','MV2colors.pkl','MV2labels.pkl')
writepickle(datasets,labels,'MV2datasets.pkl','MV2labels.pkl')

datasets, colors, labels = [[1,2,3],[1,2,3],[1,2,3]],["red","blue","green"],['placeholder','placeholder','placeholder']
writepickle(datasets,colors,labels,'P6700datasets.pkl','P6700colors.pkl','P6700labels.pkl')
writepickle(datasets,colors,labels,'CARB24PH1datasets.pkl','CARB24PH1colors.pkl','CARB24PH1labels.pkl')
writepickle(datasets,colors,labels,'CARB24PH2datasets.pkl','CARB24PH2colors.pkl','CARB24PH2labels.pkl')
writepickle(datasets,colors,labels,'EPA27datasets.pkl','EPA27colors.pkl','EPA27labels.pkl')
writepickle(datasets,colors,labels,'SVATdatasets.pkl','SVATcolors.pkl','SVATlabels.pkl')
"""

# given_databases is the master dictionary that holds all the keys(available databases) and values(datasets, colors, and labels/trucknames) for each database
given_databases = {"CARB24 PH1" : [readpickle('CARB24PH1datasets.pkl','CARB24PH1labels.pkl')],"CARB24 PH2" : [readpickle('CARB24PH2datasets.pkl','CARB24PH2labels.pkl')], "EPA27" : [readpickle('EPA27datasets.pkl','EPA27labels.pkl')],
                    "P6700" : [readpickle('P6700datasets.pkl','P6700labels.pkl')] , "SVAT" : [readpickle('SVATdatasets.pkl','SVATlabels.pkl')], "MV2" : [readpickle('MV2datasets.pkl','MV2labels.pkl')]}
# chosen_comparison, chosen_database are dictionaries that hold the user specified database and comparison(datasets)
chosen_comparison = {}
chosen_database = {}
input_data_name = ""

# row order is the set order of rows to format the data (goes Capital letters in alphabetical order to Lowercase letters in alphabetical order)
row_order = ['APS_EngineSpeed_TS', 'EGR1_egc_CalibPos', 'TimeStamp', 'ahiac_AhiDutyCycle', 'ahiac_AhiFuelFlow', 'asm_SensValDpfDiffPres', 'atcm_UipCrystLoad', 'atio_AP_AveragePressure', 'atio_ATIObdStatus', 'atio_ActiveState', 'atio_AirTankPressure', 'atio_SignalCondSB', 'atr_PARK_ENG_STATUS_MASK', 'atr_RegenActiveWorkingTimer', 'atr_RegenTempTarget',
              'atrc_ATLoadStatus', 'atrc_ATLoadStatusDemPark', 'atrc_Scr2sDemState', 'atrc_Scr2sRegenEndedFlag', 'atrc_Scr2sStep1MinTimeFinishedF', 'ats_DpfSootLoad', 'ats_SootRatioBackupReg', 'ats_SootRatioKf', 'ats_SootRatioPm', 'atsp_ScrSulfPoisLoad', 'atts_TmScrTempOut', 'eamc_EAMode', 'eamc_EngineMode', 'ens_EngineStatusBits', 'hid_AhiFlowDem',
                'hid_FuelFlowFfNom', 'hid_FuelFlowFfNomRed', 'hid_MaxFuelValue', 'hid_O2MaxFuelMapValue', 'mc_EngineMode', 'mfv_ExhaustMassFlow', 'rclo_HcRegenStartTimeFlag', 'rpd_RailPressureDemand', 'rpe_RailPressure', 'se_AhiFuelPres', 'se_AmbAirTemp', 'se_CoolantTemp', 'se_CrCasePres', 'se_DpfDiffPres', 'se_DpfTempOut', 'se_EngExhTempOut', 'se_FanSpd',
                  'se_HcHeatTempOut', 'se_NOxInLevel', 'se_NOxOutLevel', 'se_SCROutTempOut', 'tc_EngLoadAtCurEspd', 'tc_EngineTrqMode', 'tc_IndTrqValue', 'tc_TorqueValue', 'tm_AdvAng', 'unco_UreaPressureFilt'] 
SVAT_rows = ["ahiac_AhiDutyCycle", "ahiac_AhiFuelFlow", "APS_EngineSpeed_TS", "atcm_UipCrystLoad", "atio_ActiveState", "atio_AirTankPressure", "atio_AP_AveragePressure", "atio_ATIObdStatus", "atio_SignalCondSB", "atr_PARK_ENG_STATUS_MASK", "atr_RegenActiveWorkingTimer", "atr_RegenTempTarget", "atrc_ATLoadStatus", "atrc_ATLoadStatusDemPark", "atrc_Scr2sDemState", 
             "atrc_Scr2sRegenEndedFlag", "atrc_Scr2sStep1MinTimeFinishedF", "ats_DpfSootLoad", "attp_TmScrTemp", "atts_DpfTempOutStatus", "atts_EngExhTempStatus", "atts_HcHeatTempInStatus", "doctm_DocTempOut", "eamc_EAMode", "eamc_EngineMode", "EGR1_egc_CalibPos", "ens_EngineStatusBits", "ExhaustManifoldPressure", "mc_EngineMode", "mfv_ExhaustMassFlow", "rclo_HcRegenStartTimeFlag", 
             "rpd_RailPressureDemand", "rpe_RailPressure", "scrtm_ScrTempOut", "se_AhiFuelPres", "se_AmbAirTemp", "se_CoolantTemp", "se_CrCasePres", "se_DpfDiffPres", "se_DpfTempIn", "se_EatsTempOut", "se_EngExhTempOut", "se_FanSpd", "se_FuelPres", "se_NOxInLevel", "se_NOxOutLevel", "se_OilPres", "ssw_StopSwitchState", "tc_EngineTrqMode", "tc_EngLoadAtCurEspd", "tc_IndTrqValue", "tc_TorqueValue", 
             "TimeStamp", "tm_AdvAng", "uiptm_UipTempOut", "unco_UreaPressureFilt"]
EPA27_rows = []
# The Dataset_formatter function works to format from the .txt file to a .csv file as well as in the given row order
# datafilename is the name of the file in which data needs to be formatted and extracted
# row_order, see above
# data is the pandas DataFrame used to actually hold the data extracted from the .txt file
def dataset_formatter(datafilename,r_order): 
        data = pd.read_csv(datafilename,sep="\t",engine="python")
        data.columns = data.columns.str.strip("'\"")
        data = data.apply(pd.to_numeric, errors='coerce') # makes sure everything is a number value (so data that is a string value is not supported at this time), and makes it a NAN if not a number
        data.dropna(how='all', inplace=True)  # these two lines remove any data that is NAN or not a numeric value
        data.dropna(axis=1, how='all', inplace=True) 
        data = data.reindex(columns=[col for col in r_order if col in data.columns])# this reindexs the input column order to match the data column order
        return data

# The pdf_generator function works to print out an informational sheet that tells the user certain statistics from the plotted data
# data is the input data
# data results_str is the list that holds all the strings that print out data statistics
# names are the list of available parameters from the input data
# i is the int variable holding the index location of the specified parameter
def pdf_generator(data,str1,str2,str3,str4,names,i):
    delta = np.max(np.abs(np.diff(data[names[i]].astype(float)))) # delta works to find the distance between the input data and the average line, to compare changes and jumps in data easily
    time1, time2 = (data["TimeStamp"].iloc[np.argmax(delta)],data["TimeStamp"].iloc[np.argmax(delta)]+1) 

    page = FPDF()
    page.add_page()
    page.set_font("Arial", size = 12)
    page.set_title("Data Results")

    x_loc, y_loc1 = (5,5)
    for a,b,c,d in zip(str1,str2,str3,str4):
        page.text(x_loc,y_loc1,a)
        y_loc1+=10
        page.text(x_loc,y_loc1,b)
        y_loc1+=10
        page.text(x_loc,y_loc1,c)
        y_loc1+=10
        page.text(x_loc,y_loc1,d)
        y_loc1+=10

    page.output('DataResults.pdf')

# The get_row_names function works to extract the parameter names from the input data
def get_row_names(data):
    return data.columns.tolist()

# The Time_Finder function dynamically sets the time intervals based on Parked Regen parameters, currently functioning off of time, will shift to engine mode in future
# beg_time, active_time, and post_times are lists that hold the first and last "TimeStamp" value for each set beginning, active, or post section of the regen
# row_names is the variable that holds the available row names in the input data
# regen_act_index, max_timer_value, and regen_temp_target_index all serve as index holding variables to hold the positions of the interval determining values
# data_index is the indexing variable for moving through the data while searching for the time values
# conditional is simply a boolean variable that goes true and false in order to control the while statements
def Time_Finder(data):# this function dynamically sets the time intervals based on Parked Regen parameters

    beg_time = [0,0]# create arrays that will contains the times
    active_time = [0,0]
    post_time = [1,0]
    row_names = get_row_names(data) # get each of the row names available in the array

    regen_act_index = row_names.index('atr_RegenActiveWorkingTimer')# mark the index of the regen active time row
    max_timer_value = np.max(data['atr_RegenActiveWorkingTimer'])# find the maximum value of the regen active time row
    regen_temp_target_index = row_names.index('atr_RegenTempTarget')# mark the index of the regen temp target

    data_index = 0 # sets the initial index as the very first data point
    conditional = True 
    while conditional:# while loop goes through the entire data set while the conditional is set to true
        if data.iloc[data_index,regen_temp_target_index] == 440: # if the data value at the integer location (base on the row and column index), is equal to the initial regen temp target
            beg_time[0] = data_index # set the first beginning interval value to the found index
            conditional=False # end the while loop
        data_index +=1 # keep adding to index in order to progress through dataset

    conditional = True # repeat the process to find the second beginning interval value
    while data_index<len(data):
        if data.iloc[data_index,regen_act_index] > 0:
            beg_time[1] = data_index
            break
        data_index +=1

    active_time[0] += beg_time[1] # set the first active time value to the second beginning interval value (they will be the same since one ends as the other begins)
    
    conditional = True 
    while conditional:
        if data.iloc[data_index,regen_act_index] == 2300 or data.iloc[data_index,regen_act_index] == max_timer_value: # if the data value at the integer location (base on the row and column index), is equal to the final regen time value
            active_time[1] = data_index # set the first beginning interval value to the found index
            conditional=False 
        data_index +=1 

    post_time[0] += active_time[(len(active_time)-1)] # set the first end time value to the second active interval value
    post_time[1] = len(data)-1 # set the final end time value to the very last data point

    return [beg_time,active_time,post_time] # return each of the times in one master array
    
# The activeintgraphs function serves as a way to easy find the regen timing values for ALL datasets, by looping through the previous Time_Finder function
# times is a list that holds all the times generated from the repeated TimeFinder function
# x_active_val is a dictionary that will hold the labels for each of the datasets, as well as there respective times
# smallest delta holds the smallest amount between the start and end time values across all datasets, in which the delta is used to set the x-axis size of the graphs
def activeintgraphs(dtsets,lbls):
    times = []
    x_active_val = {}
    for a, dataset in enumerate(dtsets):
        times.append(Time_Finder(dtsets[a]))
        x_active_val[lbls[a]] = times[a][0][0], times[a][2][1]

    smallestdelta = 999999999
    for key in times:
        if key[2][1]-key[0][0] < smallestdelta:
            smallestdelta = key[2][1]-key[0][0]
    x_active_val["delta"] = smallestdelta
    
    return x_active_val

# The appendextrema function works to generate the maximum and minimum values of each line
# maxs_x, maxs_y, mins_x, mins_y are the lists that hold the maximum and minimum values respectively
# x,y are the values of the x and y axes
def appendextrema(maxs_x,maxs_y,mins_x,mins_y,x,y):
    max_idx,  min_idx  = np.argmax(y),np.argmin(y)
    maxs_x.append(x.iloc[max_idx])
    maxs_y.append(y.iloc[max_idx])
    mins_x.append(x.iloc[min_idx])
    mins_y.append(y.iloc[min_idx])

# The plotformat function works to finish up the plotting of the generated figure, by adding the min/max points, a title, labels, and a legend
def plotformat(maxs_x,maxs_y,mins_x,mins_y,names,i):
    plt.scatter(maxs_x,maxs_y,color='red')
    plt.scatter(mins_x,mins_y,color='blue')
    plt.title(f"{names[i]} over time")
    plt.xlabel("TimeStamp [sec]")
    plt.ylabel(f"{names[i]} [Same Units as Vision]")
    plt.legend()

# The cursortrackingcode function allows for cursor tracking on the generated graph figures
# fig is the name of the figure in which the cursor tracking will occur
# datasets are the datasets printed on the figure (in which to access the values for the cursor readout)
# names is the list of available parameters 
# i is the index of the specific parameter chosen
# option is used to determine if the cursor tracking is need for the entire trucks in a given database, or if only specific trucks were chosen
def cursortrackingcode(fig,datasets,names,i,labels,option):
    text_box = fig.text(0.5, 0.02, '', ha='center', fontsize=10, bbox=dict(facecolor='white', alpha=0.5))
    last_x = None
    # this function runs as the mouse is moved, updating when the mouse is in the window and the distance from the last value at which was readout is greater than .05 pixels
    def on_mouse_move(event):
        if event.inaxes is not None:
            if last_x is None or abs(x_val - last_x) > 0.05:
                x_val = event.xdata
                y_vals = []
                text = fr'$\bf{{Time:}}$ {x_val:.2f} sec,'
                if option == "entire":
                    for a, dataset in enumerate(datasets):
                        y_vals.append (np.interp(x_val, datasets[a]["TimeStamp"], datasets[a][names[i]]))
                        text += f' $\\bf{{{labels[a]}}}$: {y_vals[a]:.2f},'
                        #{labels[a]}:
                else:
                    idx = 0
                    for a, dataset in chosen_comparison.items():
                        y_vals.append (np.interp(x_val, dataset["TimeStamp"], dataset[names[i]]))
                        text += f' $\\bf{{{a}}}$: {y_vals[idx]:.2f},'
                        #{a}
                        idx +=1
                text_box.set_text(text)
                fig.canvas.draw_idle()
    fig.canvas.mpl_connect('motion_notify_event', on_mouse_move)

delta_y_val = []# stores the distances from the input line to the average line
common_x = [] # stores the common_x values in which to calculate the average on 

# the Averageline function works to plot the average line of the chosen comparison trucks and the input truck
# all_x, all_y is a list of all x/y values for each of those trucks
# inputdata_y is a list of the y values specific only to the inputdata
# common_x_min, common_x_max are the minimum/maximum x axis index across all the x axes plotted
# common_x is the generated x_axis to plot the average on
# interpolated_y is the generated interpolated y values for each of the datasets when comparing their x_axes to the common_x axes
# avg_y_val is the average of all the interpolated y values
# min_len finds the minimum number of points between the avg_y_vals and the input y-data, which ever one is smaller is what the two are adapted to for consistency
def averageline(all_x, all_y, inputdata_y):
    global delta_y_val, common_x

    common_x_min, common_x_max = min(min(x) for x in all_x[:-1]),max(max(x) for x in all_x[:-1]) # finding out where the very first x value and very last x value are between all the datasets
    common_x = np.linspace(common_x_min,common_x_max,len(inputdata_y)) # creating a new, common_x axis, in which is from those x_axis mins and maxs, with the number of points equal to that of the inputdata_y values
    interpolated_y = [np.interp(common_x,x_val,y_val) for x_val, y_val in zip(all_x[:-1], all_y[:-1])] # 
    avg_y_val = np.mean(interpolated_y, axis=0)
    min_len = min(len(avg_y_val), len(inputdata_y))
    inputdata_y, avg_y_val = inputdata_y[:min_len], avg_y_val[:min_len]
    delta_y_val = [inputdata_y[a]-avg_y_val[a] for a, avg in enumerate(avg_y_val)]
    plt.plot(common_x,avg_y_val,color="black",linestyle="dashed",label="Average Line")

# the Deltaplotter function plots the delta line between the average line and the input data
def deltaplotter(common_x,delta_y_val):
    fig_delta = plt.figure(figsize=(22, 16))
    plt.grid(True)
    plt.plot(common_x,delta_y_val,color="red")
    plt.xlabel("Time [sec]")
    plt.ylabel("Delta between average line and input data line [#]")

    plt.title("Delta from average line")
    fig_delta.savefig("Delta.pdf")
    plt.close(fig_delta)

# this is a function that generates a graph with multiple parameters, in which you can view multiple common parameters over the same time interval at the same time
def multi_parameter_graph(data,pdf):
    fig, axs = plt.subplots(1,figsize=(22, 16))
    fig.subplots_adjust(right = .75)
    ax2 = axs.twinx()
    ax3 = axs.twinx()
    plt.grid()

    ax2.spines["right"].set_position(("axes", 1.2))
    ax2.spines["right"].set_visible(True)
    
    parameters= ["se_AhiFuelPres", "se_DpfDiffPres", "se_EngExhTempOut","se_HcHeatTempOut","se_SCROutTempOut","se_DpfTempOut","ahiac_AhiDutyCycle"]

    for ax_,idx,c in zip ([axs,axs,ax2,ax2,ax2,ax2,ax3],[0,1,2,3,4,5,6],['deeppink','aqua', 'chocolate', 'seagreen', 'deepskyblue','salmon','indigo']):
        ax_.plot(data["TimeStamp"],data[parameters[idx]],label=parameters[idx],color=c)[0]
    
    maxs_y = [data[a].dropna().max() for a in parameters]
    maxs_x = [data.loc[data[a].idxmax(),"TimeStamp"] for a in parameters]
    mins_y = [data[a].dropna().min() for a in parameters]
    mins_x = [data.loc[data[a].idxmin(),"TimeStamp"] for a in parameters]
    delta, time1, time2 = [],[],[]
    for a in parameters:
        diffs = np.abs(np.diff(data[a].astype(float)))
        max_idx = np.argmax(diffs)
        delta.append(float(diffs[max_idx]))
        time1.append(float(data["TimeStamp"].iloc[max_idx]))
        time2.append(float(data["TimeStamp"].iloc[max_idx+1]))
    avg = [statistics.fmean(data[a]) for a in parameters]

    for ax_,x,y in zip ([axs,axs,ax2,ax2,ax2,ax2,ax3], maxs_x, maxs_y):
        ax_.scatter(x,y,color='red')
    for ax_,x,y in zip ([axs,axs,ax2,ax2,ax2,ax2,ax3], mins_x, mins_y):
        ax_.scatter(x,y,color='mediumblue')

    axs.set_xlabel("Overall Time [sec]")
    axs.set_ylabel("Pressure [psi]")
    axs.set_title("General Regen data over time")
    ax2.set_ylabel("Temperature [C]")
    ax3.set_ylabel("Percentage [%]")
    axs.legend(loc='upper left')
    ax2.legend(loc='upper center')
    ax3.legend(loc='upper right')
   
    page = FPDF()
    page.add_page()
    page.set_font("Arial", size = 12)
    page.set_title("Data Results")
    data_results_str = [f"{parameters[0]} Max Value: {maxs_y[0]} @ {maxs_x[0]} sec", f"{parameters[0]} Min Value: {mins_y[0]} @ {mins_x[0]} sec",f"{parameters[0]} Max Delta: {delta[0]} between {time1[0]} and {time2[0]} sec",f"Average {parameters[0]}: {avg[0]}",f"{parameters[1]} Max Value: {maxs_y[1]} @ {maxs_x[1]} sec", 
    f"{parameters[1]} Min Value: {mins_y[1]} @ {mins_x[1]} sec",f"{parameters[1]} Max Delta: {delta[1]} between {time1[1]} and {time2[1]} sec",f"Average {parameters[1]}: {avg[1]}",f"{parameters[2]} Max Value: {maxs_y[2]} @ {maxs_x[2]} sec", f"{parameters[2]} Min Value: {mins_y[2]} @ {mins_x[2]} sec", 
    f"{parameters[2]} Max Delta: {delta[2]} between {time1[2]} and {time2[2]} sec",f"Average {parameters[2]}: {avg[2]}",f"{parameters[3]} Max Value: {maxs_y[3]} @ {maxs_x[3]} sec", f"{parameters[3]} Min Value: {mins_y[3]} @ {mins_x[3]} sec",f"{parameters[3]} Max Delta: {delta[3]} between {time1[3]} and {time2[3]} sec",
    f"Average {parameters[3]}: {avg[3]}",f"{parameters[4]} Max Value: {maxs_y[4]} @ {maxs_x[4]} sec", f"{parameters[4]} Min Value: {mins_y[4]} @ {mins_x[4]} sec", f"{parameters[4]} Max Delta: {delta[4]} between {time1[4]} and {time2[4]} sec",f"Average {parameters[4]}: {avg[4]}",
    f"{parameters[5]} Max Value: {maxs_y[5]} @ {maxs_x[5]} sec", f"{parameters[5]} Min Value: {mins_y[5]} @ {mins_x[5]} sec",f"{parameters[5]} Max Delta: {delta[5]} between {time1[5]} and {time2[5]} sec",f"Average {parameters[5]}: {avg[5]}",f"{parameters[6]} Max Value: {maxs_y[6]} @ {maxs_x[6]} sec", 
    f"{parameters[6]} Min Value: {mins_y[6]} @ {mins_x[6]} sec", f"{parameters[6]} Max Delta: {delta[6]} between {time1[6]} and {time2[6]} sec",f"Average {parameters[6]}: {avg[6]}"]
    x_loc, y_loc1 = (5,5)
    count = 0
    for a in data_results_str:
        page.text(x_loc,y_loc1,a)
        y_loc1+=5
        count +=1
        if count == 4:
            y_loc1+=10
            count = 0
        

    page.output('DataResults.pdf')

    text_box = axs.figure.text(0.5, 0.02, '', ha='center', fontsize=12, bbox=dict(facecolor='white', alpha=0.5))

    last_x = None

    def on_mouse_move(event):
        if event.inaxes is not None:
            if last_x is None or abs(x_val - last_x) > 0.05:
                x_val = event.xdata
                y1_val, y2_val, y3_val, y4_val, y5_val, y6_val,y7_val = (np.interp(x_val, data["TimeStamp"], data[parameters[0]]),np.interp(x_val, data["TimeStamp"], 
                data[parameters[1]]),np.interp(x_val, data["TimeStamp"], data[parameters[2]]),np.interp(x_val, data["TimeStamp"], data[parameters[3]]),
                np.interp(x_val, data["TimeStamp"], data[parameters[4]]),np.interp(x_val, data["TimeStamp"], data[parameters[5]]),np.interp(x_val, data["TimeStamp"], data[parameters[6]]))
                text_box.set_text(f'Time: {x_val:.2f} sec, se_AhiFuelPres: {y1_val:.2f}, se_DpfDiffPres: {y2_val:.2f}, se_EngExhTempOut: {y3_val:.2f}, se_HcHeatTempOut: {y4_val:.2f}, se_SCROutTempOut: {y5_val:.2f}, se_DpfTempOut: {y6_val:.2f}, ahiac_AhiDutyCycle: {y7_val:.2f}')
                fig.canvas.draw_idle()

    fig.canvas.mpl_connect('motion_notify_event', on_mouse_move)
    plt.show()
    pdf.savefig(fig)

# The standard_graph_creator_regen_specific runs the graph generation for regen standardized timing on specific trucks
# names is the names of the available columns (parameters)
# i is the index of the specific parameter needed
# data is the input data set
# input_parameter is the specific parameter needed (different from names[i] because it can hold all or multi)
# pdf is the name of the pdfPages file to print the graphs to
# dtsets is the datasets to be graphed
# lbls is the label set to be graphed
# input_data_name is the new label for the input dataset
def standard_graph_creator_regen_specific(names,i,data,input_parameter,pdf,dtsets,lbls,input_data_name):
    global chosen_comparison,x_active_val

    if input_data_name not in  chosen_comparison: 
        dtsets.append(data)
        lbls.append(input_data_name)
        chosen_comparison[input_data_name] = data
        x_active_val = activeintgraphs(dtsets,lbls)
        
    fig = plt.figure(i,figsize=(22, 16))
    maxs_x, maxs_y, mins_x, mins_y, all_x, all_y = [],[],[],[],[],[]
            
    plt.grid(True)
    for a, b in chosen_comparison.items():
        start_idx, end_idx = x_active_val[a][0], x_active_val[a][1]
        y_values = b[names[i]].iloc[start_idx:end_idx]
        x_values = pd.Series(np.linspace(0, (end_idx-start_idx)/10, num=y_values.size))
        all_x.append(x_values)
        all_y.append(y_values)
        plt.plot(x_values, y_values, label=a)
        appendextrema(maxs_x,maxs_y,mins_x,mins_y,x_values,y_values)
    if len(all_x) > 1:
        averageline(all_x,all_y,chosen_comparison[input_data_name][names[i]])
    plotformat(maxs_x,maxs_y,mins_x,mins_y,names,i)
    deltaplotter(common_x,delta_y_val)
    if input_parameter != 'all':
        data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std = [],[],[],[]
        a=0
        for key, value in chosen_comparison.items():
            data_results_str_maxs.append (f"{key} Max Value: {maxs_y[a]} @ {maxs_x[a]} sec")
            data_results_str_mins.append (f"{key} Min Value: {mins_y[a]} @ {mins_x[a]} sec")
            data_results_str_mean.append(f"{key} Mean: {np.mean(value[names[i]])}")
            data_results_str_std.append(f"{key} Standard Deviation: {np.std(value[names[i]])}")
            a +=1
        pdf_generator(data,data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std,names,i)
        cursortrackingcode(fig,dtsets,names,i,lbls,"specific")
        plt.show()
    pdf.savefig(fig)
    plt.close(fig)
    print("Regen graphs printed.")

# The standard_graph_creator_regen_specific runs the graph generation for general, non-standardized timing on specific trucks
# names is the names of the available columns (parameters)
# i is the index of the specific parameter needed
# data is the input data set
# input_parameter is the specific parameter needed (different from names[i] because it can hold all or multi)
# pdf is the name of the pdfPages file to print the graphs to
# input_data_name is the new label for the input dataset
def standard_graph_creator_general_specific(names,i,data,input_parameter,pdf,input_data_name):
        global chosen_comparison

        if input_data_name not in  chosen_comparison:
            chosen_comparison[input_data_name] = data
    
        fig = plt.figure(figsize=(22, 16))
        maxs_x, maxs_y, mins_x, mins_y,all_x,all_y = [],[],[],[],[],[]
               
        plt.grid(True)
        for a, b in chosen_comparison.items():
            x,y = b["TimeStamp"],b[names[i]]
            all_x.append(x)
            all_y.append(y)
            plt.plot(x,y, label = a)
            appendextrema(maxs_x,maxs_y,mins_x,mins_y,x,y)
        if len(all_x) > 1:
            averageline(all_x,all_y,chosen_comparison[input_data_name][names[i]])
        plotformat(maxs_x,maxs_y,mins_x,mins_y,names,i)
        deltaplotter(common_x,delta_y_val)
        if input_parameter != 'all':
            data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std = [],[],[],[]
            a=0
            for key, value in chosen_comparison.items():
                data_results_str_maxs.append (f"{key} Max Value: {maxs_y[a]} @ {maxs_x[a]} sec")
                data_results_str_mins.append (f"{key} Min Value: {mins_y[a]} @ {mins_x[a]} sec")
                data_results_str_mean.append(f"{key} Mean: {np.mean(value[names[i]])}")
                data_results_str_std.append(f"{key} Standard Deviation: {np.std(value[names[i]])}")
                a +=1
            pdf_generator(data,data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std,names,i)
            cursortrackingcode(fig,datasets,names,i,labels,"specific")
            plt.show()
        pdf.savefig(fig)
        plt.close(fig)
        print("General graphs printed.")

# The standard_graph_creator_regen_specific runs the graph generation for regen standardized timing, on all trucks
# names is the names of the available columns (parameters)
# i is the index of the specific parameter needed
# data is the input data set
# input_parameter is the specific parameter needed (different from names[i] because it can hold all or multi)
# pdf is the name of the pdfPages file to print the graphs to
# dtsets is the datasets to be graphed
# lbls is the label set to be graphed
# input_data_name is the new label for the input dataset
def standard_graph_creator_regen(names,i,data,input_parameter,pdf,dtsets,lbls,input_data_name):
        global x_active_val

        if lbls[-1] != (input_data_name):
            dtsets.append(data)
            lbls.append(input_data_name)
            chosen_comparison[input_data_name] = data
            x_active_val = activeintgraphs(dtsets,lbls)
        # plotting all the historical data lines and their max/min points
        fig = plt.figure(i,figsize=(22, 16))

        maxs_y,maxs_x,mins_y,mins_x,all_x,all_y = [],[],[],[],[],[]
        plt.grid(True)
        for dataset, label in zip(dtsets, lbls):
            start_idx, end_idx = x_active_val[label][0], x_active_val[label][1]
            y_values = dataset[names[i]].iloc[start_idx:end_idx]
            x_values = pd.Series(np.linspace(0, (end_idx-start_idx)/10, num=y_values.size))
            all_x.append(x_values)
            all_y.append(y_values)

            plt.plot(x_values, y_values, label=label)
            appendextrema(maxs_x,maxs_y,mins_x,mins_y,x_values,y_values)
        if len(all_x) > 1:
            averageline(all_x,all_y,dtsets[-1][names[i]])
        plotformat(maxs_x,maxs_y,mins_x,mins_y,names,i)
        deltaplotter(common_x,delta_y_val)

        if input_parameter != 'all':
            data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std = [],[],[],[]
            for a, dataset in enumerate(dtsets):
                data_results_str_maxs.append (f"{lbls[a]} Max Value: {maxs_y[a]} @ {maxs_x[a]} sec")
                data_results_str_mins.append (f"{lbls[a]} Min Value: {mins_y[a]} @ {mins_x[a]} sec")
                data_results_str_mean.append(f"{lbls[a]} Mean: {np.mean(dataset[names[i]])}")
                data_results_str_std.append(f"{lbls[a]} Standard Deviation: {np.std(dataset[names[i]])}")
            pdf_generator(data,data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std,names,i)
            cursortrackingcode(fig,dtsets,names,i,lbls,"entire")
            plt.show()
        pdf.savefig(fig)
        plt.close(fig)
        print("Regen graphs printed.")
        
# The standard_graph_creator_general runs the graph generation for general, non-standardized timing for all trucks
# names is the names of the available columns (parameters)
# i is the index of the specific parameter needed
# data is the input data set
# input_parameter is the specific parameter needed (different from names[i] because it can hold all or multi)
# pdf is the name of the pdfPages file to print the graphs to
# dtsets is the datasets to be graphed
# lbls is the label set to be graphed
# input_data_name is the new label for the input dataset
def standard_graph_creator_general(names,i,data,input_parameter,pdf,dtsets,lbls,input_data_name):
        
        if lbls[-1] != (input_data_name):
            dtsets.append(data)
            lbls.append(input_data_name)

        fig = plt.figure(i,figsize=(22, 16))
        maxs_x, maxs_y, mins_x, mins_y,all_x,all_y = [],[],[],[],[],[]
         
        plt.grid(True)
        for a, l in zip(dtsets,lbls):
            x,y = a["TimeStamp"],a[names[i]]
            all_x.append(x)
            all_y.append(y)
            plt.plot(a["TimeStamp"],a[names[i]],label = l )
            appendextrema(maxs_x,maxs_y,mins_x,mins_y,x,y)
        if len(all_x) > 1:
            averageline(all_x,all_y,dtsets[-1][names[i]])
        plotformat(maxs_x,maxs_y,mins_x,mins_y,names,i)

        if input_parameter != 'all':
            data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std = [],[],[],[]
            for a, dataset in enumerate(dtsets):
                data_results_str_maxs.append (f"{lbls[a]} Max Value: {maxs_y[a]} @ {maxs_x[a]} sec")
                data_results_str_mins.append (f"{lbls[a]} Min Value: {mins_y[a]} @ {mins_x[a]} sec")
                data_results_str_mean.append(f"{lbls[a]} Mean: {np.mean(dataset[names[i]])}")
                data_results_str_std.append(f"{lbls[a]} Standard Deviation: {np.std(dataset[names[i]])}")
            pdf_generator(data,data_results_str_maxs, data_results_str_mins, data_results_str_mean, data_results_str_std,names,i)
            cursortrackingcode(fig,dtsets,names,i,lbls,"entire")
            plt.show()
        pdf.savefig(fig)
        plt.close(fig)
        print("General graphs printed.")



# this function adds the input dataset into the historical data frame, and permanently saves it to the .pkl file used to access the historical data
def add_data(datasets, labels,filename, labelname,ds_filename,ls_filename):
    for key, val in chosen_database.items():
        if key == "SVAT":
            r_order = SVAT_rows
        else:
            r_order = row_order
    datasets.append(dataset_formatter(filename, r_order))
    labels.append(labelname)
    idx_input, idx_newadd = (len(datasets)-2, len(datasets)-1)
    datasets[idx_input], datasets[idx_newadd] = datasets[idx_newadd], datasets[idx_input]
    labels[idx_input], labels[idx_newadd] = labels[idx_newadd], labels[idx_input]

    writepickle(datasets,labels,ds_filename,ls_filename)
    
    print("Data Added to Database Successfully")
    