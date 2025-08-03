# HDBTool2.0
# Created by Noah Hickman, Powertrain Integration Co-Op 2025

# this acts as the only file the user will need to run in order to generate historical data comparison (apart from the .txt file formatter)

# importing libraries
import tkinter as tk
import pandas as pd
import matplotlib.pyplot as plt
import pickle
import os
import webbrowser
import sv_ttk
import numpy as np

#import certain modules
from tkinter import filedialog, messagebox, ttk, simpledialog
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime
#set initial working directory 
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Class for simple data management (formatting, plotting, loading databases, etc)
class DataManager:
    # creating the class instance 
    def __init__(self):
        self.data_folder = os.getcwd() #this will take the folder from the working directory (where the script is located)
        self.data = None
        self.win_filename = None
        self.database = None
        self.datasets = None
        self.labels = None
        self.typed_filename = None
        self.common_x = None
        self.avg_y_val = None
        self.given_databases = {}
        self.given_trucks = []
        self.all_usable_params = None
    
    def writepickle(self, datasets, labels, db_name): # overwrites database .pkl files or makes a new one
        ds_filename = os.path.join(self.data_folder, f'{db_name}datasets.pkl')
        ls_filename = os.path.join(self.data_folder, f'{db_name}labels.pkl')
        with open(ds_filename, 'wb') as file:
            pickle.dump(datasets, file)
        with open(ls_filename, 'wb') as file:
            pickle.dump(labels, file)
        print("New .pkl files written.")

    def readpickle(self, db_name): # loads the .pkl files 
        ds_file = os.path.join(self.data_folder, f"{db_name}datasets.pkl")
        ls_file = os.path.join(self.data_folder, f"{db_name}labels.pkl")
        if os.path.exists(ds_file) and os.path.exists(ls_file):
            with open(ds_file, 'rb') as ds_f, open(ls_file, 'rb') as ls_f:
                datasets = pickle.load(ds_f)
                labels = pickle.load(ls_f)
                self.given_databases[db_name] = [datasets, labels]
                print(f"Loaded {db_name}")
        else:
            print(f"Files for {db_name} not found.")

    def get_available_databases(self): # get the .pkl files from directory
        files = os.listdir(self.data_folder)
        db_names = set()
        for f in files:
            if f.endswith('datasets.pkl'):
                db_names.add(f.replace('datasets.pkl', ''))
        return list(db_names)

    def load_input_data(self):# load the incoming data, given by file explorer prompt, format to consistent format
        self.win_filename = filedialog.askopenfilename(title="Choose your working file (data to compare AGAINST database):: ", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))) 
        if self.win_filename == '':
            messagebox.showerror("Error", "File not selected. Try again.")
        try:
            self.data = pd.read_csv(self.win_filename,sep="\t",engine="python")
            self.data.columns = self.data.columns.str.strip("'\"")
            self.data = self.data.apply(pd.to_numeric, errors='coerce') # makes sure everything is a number value (so data that is a string value is not supported at this time), and makes it a NAN if not a number
            self.data.dropna(how='all', inplace=True)  # these two lines remove any data that is NAN or not a numeric value
            self.data.dropna(axis=1, how='all', inplace=True) 
            return True
        except Exception as e:
            print(f"Failed to load data: {e}")
            return False

    def get_param_names(self,datasets=None):# get the parameter names from the data file for the drop down menu
        if datasets:
            for i, df in enumerate(datasets):
                if len(datasets) > 1:
                    common = set(datasets[0].columns)
                    for i, df in enumerate(datasets[1:], 1):
                        current_set = set(df.columns)
                        common &= current_set
                    return sorted(common)

                elif len(datasets) == 1:
                    return sorted(datasets[0].columns)

        elif self.data is not None:
            return sorted(self.data.columns.tolist())

        print("  No data available.")
        return []
        
    def cursortrackingcode(self,fig,datasets,trucks,column,avg_x,avg_y):# cursor tracking for the graphs, draggable text box
        ax = fig.axes[0]
        text_box = ax.text(0.02, 0.98, '', transform=ax.transAxes, fontsize=10,
                       verticalalignment='top', bbox=dict(facecolor='white', alpha=0.7))

        draggable = {'press': None} # dictionary that stores the position of the text box and the mouse position
        def on_press(event):
            if event.inaxes != ax:
                return
            contains, attr = text_box.contains(event) # check if the mouse click is in text box, attr is a dictionary with where the click occurred
            if contains:
                draggable['press'] = (text_box.get_position(), (event.x, event.y)) # store original position of box, and pixel coord of mouse press

        def on_release(event): # reset drag state when released
            draggable['press'] = None

        def on_motion(event):# update the position of the text box as the mouse moves
            if draggable['press'] is None or event.inaxes != ax: # works if drag is in progress
                return
            (x0, y0), (xpress, ypress) = draggable['press'] # x0 and y0 are original position of text box, xpress and ypress are original mouse press position
            dx = (event.x - xpress) / fig.bbox.width # event.x and event.y during movement, xpress and ypress are original mouse press position
            dy = (event.y - ypress) / fig.bbox.height # using fracitions here to normalize between pixels and figure size for more smooth movement
            new_x = x0 + dx  
            new_y = y0 + dy  
            text_box.set_position((new_x, new_y))
            fig.canvas.draw_idle()

        fig.canvas.mpl_connect('button_press_event', on_press)
        fig.canvas.mpl_connect('button_release_event', on_release)
        fig.canvas.mpl_connect('motion_notify_event', on_motion)

        last_x = None
        # this function runs as the mouse is moved, updating when the mouse is in the window and the distance from the last value at which was readout is greater than .05 pixels
        def on_mouse_move(event):
            if event.inaxes is not None:
                x_val = event.xdata
                if last_x is None or abs(x_val - last_x) > 0.05:
                    x_val = event.xdata
                    text_lines = [f"Time: {x_val:.2f} sec"]
                    for i, (dataset,truck) in enumerate(zip(datasets,trucks)):
                        y_val = np.interp(x_val, dataset["TimeStamp"], dataset[column])
                        line = f"{truck}: {y_val:.2f}"
                        text_lines.append(line)
                    if avg_x is not None and avg_y is not None:
                        avg_y_val = np.interp(x_val, avg_x, avg_y)
                        text_lines.append(f"Average: {avg_y_val:.2f}")
                    text_box.set_text("\n".join(text_lines))
                    fig.canvas.draw_idle()
        fig.canvas.mpl_connect('motion_notify_event', on_mouse_move)
        
    def Time_Finder(self,data):# this function dynamically sets the time intervals based on Parked Regen parameters

        beg_time = [0,0]# create arrays that will contains the times
        active_time = [0,0]
        post_time = [1,0]
        row_names = self.get_param_names() # get each of the row names available in the array

        regen_act_index = row_names.index('atr_RegenActiveWorkingTimer')# mark the index of the regen active time row
        max_timer_value = np.max(data['atr_RegenActiveWorkingTimer'])# find the maximum value of the regen active time row
        regen_temp_target_index = row_names.index('atr_RegenTempTarget')# mark the index of the regen temp target
       
        data_index = 0 # sets the initial index as the very first data point
        while data_index<len(data):# while loop goes through the entire data set while the conditional is set to true
            if data.iloc[data_index,regen_temp_target_index] == 440: # if the data value at the integer location (base on the row and column index), is equal to the initial regen temp target
                beg_time[0] = data_index # set the first beginning interval value to the found index
                break # end the while loop
            data_index +=1 # keep adding to index in order to progress through dataset

         # repeat the process to find the second beginning interval value
        while data_index<len(data):
            if data.iloc[data_index,regen_act_index] > 0:
                beg_time[1] = data_index
                break
            data_index +=1

        active_time[0] += beg_time[1] # set the first active time value to the second beginning interval value (they will be the same since one ends as the other begins)
        
        while data_index<len(data):
            if data.iloc[data_index,regen_act_index] == 2300 or data.iloc[data_index,regen_act_index] == max_timer_value: # if the data value at the integer location (base on the row and column index), is equal to the final regen time value
                active_time[1] = data_index # set the first beginning interval value to the found index
                break 
            data_index +=1 

        post_time[0] = active_time[1] # set the first end time value to the second active interval value
        post_time[1] = len(data)-1 # set the final end time value to the very last data point

        return [beg_time,active_time,post_time] # return each of the times in one master array

    def activeintgraphs(self,dtsets,lbls):
        times = []
        x_active_val = {}
        for a, dataset in enumerate(dtsets):
            times.append(self.Time_Finder(dtsets[a]))
            x_active_val[lbls[a]] = times[a][0][0], times[a][2][1]

        smallestdelta = 999999999
        for key in times:
            if key[2][1]-key[0][0] < smallestdelta:
                smallestdelta = key[2][1]-key[0][0]
        x_active_val["delta"] = smallestdelta
        
        return x_active_val

    def averageline(self, inputdata_y):
        if len(self.all_x) <= 1:
            return
        common_x_min, common_x_max = min(min(x) for x in self.all_x[:-1]),max(max(x) for x in self.all_x[:-1]) # finding out where the very first x value and very last x value are between all the datasets
        common_x = np.linspace(common_x_min,common_x_max,len(inputdata_y)) # creating a new, common_x axis, in which is from those x_axis mins and maxs, with the number of points equal to that of the inputdata_y values
        interpolated_y = [np.interp(common_x,self.x_val,self.y_val) for self.x_val, self.y_val in zip(self.all_x[:-1], self.all_y[:-1])] # 
        avg_y_val = np.mean(interpolated_y, axis=0)
        min_len = min(len(avg_y_val), len(inputdata_y))
        inputdata_y, avg_y_val = inputdata_y[:min_len], avg_y_val[:min_len]
        self.common_x = common_x
        self.avg_y_val = avg_y_val
        plt.plot(common_x,avg_y_val,color="black",linestyle="dashed",label="Average Line")

    # stripped down regen plotting function
    def plot(self, column, selected_trucks_data, selected_trucks, option):
        if self.data is not None:
            self.all_x,self.all_y = [],[]
            selected_trucks.append(self.typed_filename)
            selected_trucks_data.append(self.data)

            output_prefix = "DatabaseGraph"
            timestamp = datetime.now().strftime("%Y-%m-%d_%I%M%S%p")
            pdf_filename = f"{output_prefix}_{timestamp}.pdf"

            if column == "all":
                columns_to_plot = self.all_usable_params
            else:
                columns_to_plot = [column]
            
            if option == "regen-standarized":
                with PdfPages(pdf_filename) as pdf:
                    for col in columns_to_plot:
                        self.all_x, self.all_y = [], []
                        fig = plt.figure(figsize=(20, 15))
                        x_active_val = self.activeintgraphs(selected_trucks_data,selected_trucks)
                        for truck_data, truck_name in zip(selected_trucks_data, selected_trucks):
                            if col not in truck_data.columns:
                                continue
                            start_idx, end_idx = x_active_val[truck_name][0], x_active_val[truck_name][1]
                            y_values = truck_data[col].iloc[start_idx:end_idx]
                            x_values = pd.Series(np.linspace(0, (end_idx-start_idx)/10, num=y_values.size))
                            plt.plot(x_values, y_values, label=truck_name)
                            self.all_x.append(x_values)
                            self.all_y.append(y_values)
                        if len(selected_trucks) >2:
                            self.averageline(selected_trucks_data[-1][col])
                        plt.title(f"Plot of {col} over Time")
                        plt.xlabel("TimeStamp")
                        plt.ylabel(col)
                        plt.grid()
                        plt.legend()
                        if column != "all":
                            if len(selected_trucks) >2:
                                self.cursortrackingcode(plt.gcf(), selected_trucks_data, selected_trucks, col,self.common_x,self.avg_y_val)
                            else:
                                self.cursortrackingcode(plt.gcf(), selected_trucks_data, selected_trucks, col,self.all_x[0],self.all_y[0])
                            plt.show()
                        pdf.savefig(fig)
                        plt.close(fig)
                        print("Graph Printed")

            else:        
                with PdfPages(pdf_filename) as pdf:
                    for col in columns_to_plot:
                        self.all_x, self.all_y = [], []
                        fig = plt.figure(figsize=(20, 15))
                        for truck_data, truck_name in zip(selected_trucks_data, selected_trucks):
                            if col not in truck_data.columns:
                                continue
                            plt.plot(truck_data["TimeStamp"], truck_data[col], label=truck_name)
                            self.all_x.append(truck_data["TimeStamp"])
                            self.all_y.append(truck_data[col])
                        if len(selected_trucks) >2:
                            self.averageline(selected_trucks_data[-1][col])
                        plt.title(f"Plot of {col} over Time")
                        plt.xlabel("TimeStamp")
                        plt.ylabel(col)
                        plt.grid()
                        plt.legend()
                        if column != "all":
                            if len(selected_trucks) >2:
                                self.cursortrackingcode(plt.gcf(), selected_trucks_data, selected_trucks, col,self.common_x,self.avg_y_val)
                            else:
                                self.cursortrackingcode(plt.gcf(), selected_trucks_data, selected_trucks, col,self.all_x[0],self.all_y[0])
                            plt.show()
                        pdf.savefig(fig)
                        plt.close(fig)
                        print("Graph Printed")

            webbrowser.open(pdf_filename)  

    
# Class for GUI management
class HistoricalDataGUI:
    # creating the class instance and the GUI window
    def __init__(self, root):
        self.root = root
        self.manager = DataManager()
        self.chosen_db = None
        self.root.title("Historical Data Viewer")

        self.param_dropdown_var, self.db_checkboxes_val, self.db_checkbutton, self.truck_checkboxes_val, self.truck_checkbutton = tk.StringVar(), {}, {},{},{}
        self.plot_button = None
        self.chosen_trucks = None
        self.usable_params = []
        
        if self.manager.load_input_data():# this if statement actually generates the GUI after the user chooses a file
            self.manager.typed_filename = os.path.basename(self.manager.win_filename)
            self.top_label = ttk.Label(root, text="Chosen File:")
            self.top_label.grid(row=0, column=1, padx=10, pady=10)
            self.chosen_file_label = ttk.Label(root, text=self.manager.typed_filename)
            self.chosen_file_label.grid(row=1, column=1, padx=10, pady=10)
            self.spacer_label = ttk.Label(root, text="------------------------------------------------------")
            self.spacer_label.grid(row=3, column=1, padx=10, pady=10)
            self.show_database_selector()
            self.show_truck_selector()
            self.show_param_selector()
            self.rename_tool()

    def rename_tool(self):# self-explanatory, lets you rename the file you chose with a button
        def rename(): # rename command for the button
            self.manager.typed_filename = tk.simpledialog.askstring("Rename Chosen File", "Enter new name:")
            self.chosen_file_label.grid_forget() 
            self.chosen_file_label = ttk.Label(self.root, text=self.manager.typed_filename)
            self.chosen_file_label.grid(row=1, column=1, padx=10, pady=10)
        rename_button = ttk.Button(self.root, text="Rename Chosen File", command=rename)
        rename_button.grid(row=2, column=1, padx=10, pady=10)



    def show_database_selector(self):# this creates the database checkboxes, and the add database button 

        for widget in self.root.grid_slaves():# regenerates database checkboxes each time the function is called
            if int(widget.grid_info()["row"]) >= 4:
                widget.destroy()

        db_label = ttk.Label(self.root, text="Select Database:")
        db_label.grid(row=4, column=0, padx=10, pady=10)

        def cb_on_off():# manages the checkboxes, if one is selected, the others are disabled, also handling the generation of truck checkboxes as database is selected
            count = sum(var.get() for var in self.db_checkboxes_val.values())

            for key, var in self.db_checkboxes_val.items():
                self.db_checkbutton[key].config(state = "normal" if count < 1 or var.get() else "disabled")
                if var.get():
                    if key not in self.manager.given_databases:
                        self.manager.readpickle(key)
                    self.show_param_selector()
            self.show_truck_selector()
        self.db_checkboxes_val.clear()
        self.db_checkbutton.clear()

        available_dbs = self.manager.get_available_databases()

        for idx, db_name in enumerate(available_dbs):# generate all your checkboxes
            self.db_checkboxes_val[db_name] = tk.BooleanVar(value=False)
            self.db_checkbutton[db_name] = ttk.Checkbutton(self.root, text=db_name, variable=self.db_checkboxes_val[db_name], onvalue=True, offvalue=False, command=cb_on_off)
            self.db_checkbutton[db_name].grid(row=idx+5, column=0)

        def add_database():# simple add database function, which is used by db_add_button
            db_name = simpledialog.askstring("Add Database", "Enter database name:")
            if db_name:
                self.manager.writepickle([], [], db_name)
                self.show_database_selector()

        db_add_button = ttk.Button(self.root, text="Add Database", command=add_database)
        db_add_button.grid(row=len(self.db_checkbutton)+5, column=0, padx=10, pady=10)



    def show_truck_selector(self):# this creates the truck checkboxes, and truck buttons (add, remove, change file)

        if not hasattr(self, 'truck_frame') or not self.truck_frame.winfo_exists():# check if the truck frame exists or not, check if the widget is actually on the screen
            self.truck_frame = tk.Frame(self.root)
            self.truck_frame.grid(row=4, column=1, rowspan=20, padx=10, pady=10)

        for widget in self.truck_frame.winfo_children():
            widget.destroy()

        self.truck_checkboxes_val ={}
        self.truck_checkbutton = {}

        truck_label = ttk.Label(self.truck_frame, text="Select Trucks:")
        truck_label.grid(row=4, column=1, padx=10, pady=10)

        self.chosen_db = None  
        for key, var in self.db_checkboxes_val.items():
            if var.get():
                self.chosen_db = key
                break
        if not self.chosen_db:
            return

        original_list = self.manager.given_databases[self.chosen_db][1] # cleaning the list to remove duplicates and make sure only one "all" value
        clean_list = [truck for truck in original_list if truck.lower() != 'all']
        truck_list = clean_list
        if 'all' not in truck_list:
            truck_list.append('all')

        def cb_on_off():
            self.chosen_trucks = []
            selected_trucks_data = []
            selected_trucks_data.append(self.manager.data)

            if self.truck_checkboxes_val['all'].get():
                for key2, var2 in self.truck_checkboxes_val.items():
                    if key2 != 'all':
                        var2.set(False)
                        self.truck_checkbutton[key2].config(state="disabled")
                self.chosen_trucks = ["all"]
                selected_trucks_data = self.manager.given_databases[self.chosen_db][0]
            else:
                for key2, var2 in self.truck_checkboxes_val.items():
                    self.truck_checkbutton[key2].config(state="normal")
                    if var2.get():
                        self.chosen_trucks.append(key2)
                        idx = self.manager.given_databases[self.chosen_db][1].index(key2)
                        selected_trucks_data.append(self.manager.given_databases[self.chosen_db][0][idx])

            self.usable_params = self.manager.get_param_names(selected_trucks_data)
            self.show_param_selector()
    
        for idx, truckkey in enumerate(truck_list):
            self.truck_checkboxes_val[truckkey] = tk.BooleanVar(value=False)
            self.truck_checkbutton[truckkey] = ttk.Checkbutton(self.truck_frame, text=truckkey, variable=self.truck_checkboxes_val[truckkey], onvalue=True, offvalue=False, command=cb_on_off)
            self.truck_checkbutton[truckkey].grid(row=idx+5, column=1)
        cb_on_off()
        
        def add_data():# this is the add data function, runs with the add data button
            db = self.chosen_db
        
            data = pd.read_csv(self.manager.win_filename,sep="\t",engine="python")
            data.columns = data.columns.str.strip("'\"")
            data = data.apply(pd.to_numeric, errors='coerce') # makes sure everything is a number value (so data that is a string value is not supported at this time), and makes it a NAN if not a number
            data.dropna(how='all', inplace=True)  # these two lines remove any data that is NAN or not a numeric value
            data.dropna(axis=1, how='all', inplace=True) 
            
            if db not in self.manager.given_databases:
                self.manager.load_pickle(db)
            datasets, labels = self.manager.given_databases.get(db, ([], []))

        
            datasets.append(data)
            labels.append(self.manager.typed_filename)
            print(f"Adding data for {self.manager.typed_filename}: {data.columns.tolist()}")
            self.manager.writepickle(datasets, labels, db)
            self.manager.readpickle(db)
            print(self.manager.given_databases[db][0][0].columns.tolist())

        
            self.manager.given_databases[db] = [datasets, labels]   
            print("Data Added to Database Successfully")
            self.show_truck_selector()
       
        def remove_data():# this is the remove data function, runs with the remove data button
            db = self.chosen_db
            if db not in self.manager.given_databases:
                print(f"No data loaded for {db}")
                return
            datasets, labels = self.manager.given_databases[db]

            for truck in self.chosen_trucks:
                if truck == 'all':
                    return
                for idx in reversed(range(len(labels))):
                    if labels[idx] in self.chosen_trucks:
                        del labels[idx]
                        del datasets[idx]
                        
            self.manager.writepickle(datasets, labels, db)
            self.manager.given_databases[db] = [datasets, labels]
            print("Data Removed from Database Successfully")
            self.show_truck_selector()

        def change_input_file():# changes the input file
            self.manager.load_input_data()
            self.show_param_selector()
            self.chosen_file_label.config(text=os.path.basename(self.manager.win_filename))
            self.manager.typed_filename = os.path.basename(self.manager.win_filename)
            self.show_database_selector()

        add_truck_button = ttk.Button(self.truck_frame, text="Add Truck", command=add_data)
        add_truck_button.grid(row=len(self.truck_checkbutton)+5, column=1, padx=10, pady=10)
        remove_truck_button = ttk.Button(self.truck_frame, text="Remove Truck", command=remove_data)
        remove_truck_button.grid(row=len(self.truck_checkbutton)+6, column=1, padx=10, pady=10)
        change_input_file_button = ttk.Button(self.truck_frame, text="Change Input File", command=change_input_file)
        change_input_file_button.grid(row=len(self.truck_checkbutton)+7, column=1, padx=10, pady=10)
        
    def show_param_selector(self):# creates the parameter selector dropdown

        for widget in self.root.grid_slaves():
            if int(widget.grid_info()["column"]) == 2:
                widget.destroy()

        params = self.usable_params
        self.manager.all_usable_params = self.usable_params
        if params:
            params = ["all"] + params 

            param_label = ttk.Label(self.root, text="Select Vision Parameter:")
            param_label.grid(row=4, column=2, padx=10, pady=10)

            self.param_dropdown_var.set(params[0])
            self.param_dropdown = ttk.OptionMenu(self.root, self.param_dropdown_var, params[0],*params)
            self.param_dropdown.grid(row=5, column=2, padx=10, pady=10)

            self.time_select_label = ttk.Label(self.root, text="Select Axis Time Format:")
            self.time_select_label.grid(row=6, column=2, padx=10, pady=10)

            self.option = ""
            def cb_on_off():
                if self.regen_stand_val.get():
                    self.as_is_check.config(state="disabled")
                    self.option = "regen-standarized"
                elif self.as_is_val.get():
                    self.regen_stand_check.config(state="disabled")
                    self.option = "as-is"
                else:
                    self.regen_stand_check.config(state="normal")
                    self.as_is_check.config(state="normal")
                    self.option = ""

            self.regen_stand_val = tk.BooleanVar(value=False)
            self.regen_stand_check = ttk.Checkbutton(self.root, text="Regen-Standardized", variable=self.regen_stand_val, onvalue=True, offvalue=False, command=cb_on_off)
            self.regen_stand_check.grid(row=7, column=2, padx=10, pady=10)
            self.as_is_val = tk.BooleanVar(value=False)
            self.as_is_check = ttk.Checkbutton(self.root, text="As-Is", variable=self.as_is_val, onvalue=True, offvalue=False, command=cb_on_off)
            self.as_is_check.grid(row=8, column=2, padx=10, pady=10)

            self.plot_button = ttk.Button(self.root, text="Plot", command=self.plot_GUIside)
            self.plot_button.grid(row=10, column=2, padx=10, pady=10)

    def plot_GUIside(self):# plot GUIside function, meaning this sets up the inputs for the DataManager plot function
        param = self.param_dropdown_var.get()
        selected_trucks = []
        selected_trucks_data = []
        for key, var in self.truck_checkboxes_val.items():
            if var.get():
                if key == 'all':
                    selected_trucks = self.manager.given_databases[self.chosen_db][1]
                    selected_trucks_data = self.manager.given_databases[self.chosen_db][0]
                    break
                else:
                    selected_trucks.append(key)
                    selected_trucks_data.append(self.manager.given_databases[self.chosen_db][0][self.manager.given_databases[self.chosen_db][1].index(key)])
                    
        self.manager.plot(param,selected_trucks_data,selected_trucks,self.option)

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = HistoricalDataGUI(root)
        sv_ttk.set_theme("dark")
        root.mainloop()
    except Exception as e:
        import traceback
        import sys
        print("An error occurred:")
        traceback.print_exc()
        input("Press Enter to close...")