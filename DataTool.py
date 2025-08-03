# DataTool.py
# Created by Noah Hickman, Powertrain Integration Co-Op 2025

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

class DataManager:
    def __init__(self):
        self.data_folder = os.getcwd()
        self.file1 = None
        self.file2 = None
        self.trucks = {}
        self.useable_params = []
        self.option = False

    def format_data(self,file):
            data = pd.read_csv(file,sep="\t",engine="python")
            data.columns = data.columns.str.strip("'\"")
            data = data.apply(pd.to_numeric, errors='coerce') # makes sure everything is a number value (so data that is a string value is not supported at this time), and makes it a NAN if not a number
            data.dropna(how='all', inplace=True)  # these two lines remove any data that is NAN or not a numeric value
            data.dropna(axis=1, how='all', inplace=True) 
            data = data.sort_index(axis=1) # this sorts the data in descending order, so that the most recent data is at the top of the list
            return data

    def load_initial_input_data(self):# load the incoming data, given by file explorer prompt, format to consistent format
        try:
            self.file1 = filedialog.askopenfilename(title="Choose first file to compare:: ", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))) 
            if self.file1 == '':
                messagebox.showerror("Error", "File not selected. Try again.")
            self.name1 = simpledialog.askstring("Truck Name", "Enter the name of the truck:")
            self.data1 = self.format_data(self.file1)
            

            self.file2 = filedialog.askopenfilename(title="Choose second file to compare:: ", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))) 
            if self.file2 == '':
                messagebox.showerror("Error", "File not selected. Try again.")
            self.name2 = simpledialog.askstring("Truck Name", "Enter the name of the truck:")
            self.data2 = self.format_data(self.file2)

            self.trucks[self.name1] = self.data1
            self.trucks[self.name2] = self.data2
            return True
        except Exception as e:
            print(f"Failed to load data: {e}")
            return False
    
    def available_params(self, selected_truck_data):
        self.useable_params = list(set.intersection(*[set(df.columns) for df in selected_truck_data]))
        self.useable_params.sort()
        return self.useable_params
    
    def cursortrackingcode(self,fig,datasets,trucks,column):# cursor tracking for the graphs, draggable text box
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
                    text_box.set_text("\n".join(text_lines))
                    fig.canvas.draw_idle()
        fig.canvas.mpl_connect('motion_notify_event', on_mouse_move)
    
    # stripped down regen plotting function
    def plot(self, column, selected_trucks_data, selected_trucks):
            print(self.option)
            self.all_x,self.all_y = [],[]
            output_prefix = "DataToolGraph"
            timestamp = datetime.now().strftime("%Y-%m-%d_%I%M%S%p")
            pdf_filename = f"{output_prefix}_{timestamp}.pdf"

            if column == "all":
                columns_to_plot = selected_trucks_data[0].columns.tolist()
            else:
                columns_to_plot = [column]

            
            with PdfPages(pdf_filename) as pdf:
                for col in columns_to_plot:
                    fig = plt.figure(figsize=(20, 15))
                    for truck_data, truck_name in zip(selected_trucks_data, selected_trucks):
                        if col not in truck_data.columns:
                            continue
                        plt.plot(truck_data["TimeStamp"], truck_data[col], label=truck_name)
                        self.all_x.append(truck_data["TimeStamp"])
                        self.all_y.append(truck_data[col])
                    plt.title(f"Plot of {col} over Time")
                    plt.xlabel("TimeStamp")
                    plt.ylabel(col)
                    plt.grid()
                    plt.legend()
                    self.cursortrackingcode(plt.gcf(), selected_trucks_data, selected_trucks, col)
                    plt.show()
                    pdf.savefig(fig)
                    plt.close(fig)
                    print("Graph Printed")
            if self.option:
                webbrowser.open(pdf_filename)  
            


class GUIManager:
    def __init__(self,root):
        self.root = root
        self.manager = DataManager()
        self.root.title("Historical Data Viewer")

        self.truck_checkboxes_val = {}
        self.truck_checkbutton = {}

        self.chosen_trucks_name = []
        self.chosen_trucks_data = []
        self.usable_params = []

        if self.manager.load_initial_input_data():
            self.truck_GUI()
            self.plot_GUI()


    def truck_GUI(self):
        if not hasattr(self, 'truck_frame') or not self.truck_frame.winfo_exists():# check if the truck frame exists or not, check if the widget is actually on the screen
            self.truck_frame = tk.Frame(self.root)
            self.truck_frame.grid(row=0, column=1, rowspan=20, padx=10, pady=10)

        for widget in self.truck_frame.winfo_children():
            widget.destroy()

        self.inserted_trucks = ttk.Label(self.truck_frame, text="Inserted Trucks:")
        self.inserted_trucks.grid(row=0, column=1, padx=10, pady=10)

        def cb_manager():
            self.chosen_trucks_name = []
            self.chosen_trucks_data = []
            for key, val in self.truck_checkboxes_val.items():
                if val.get() == True:
                    self.chosen_trucks_name.append(key)
                    self.chosen_trucks_data.append(self.manager.trucks[key])
            self.usable_params = self.manager.available_params(self.chosen_trucks_data)
            self.param_GUI()

        for idx, (key,val) in enumerate(self.manager.trucks.items()):
            self.truck_checkboxes_val[key] = tk.BooleanVar(value=False)
            self.truck_checkbutton[key] = ttk.Checkbutton(self.truck_frame, text=key, variable=self.truck_checkboxes_val[key], onvalue=True, offvalue=False, command=cb_manager)
            self.truck_checkbutton[key].grid(row=idx+1, column=1)

        top_label = ttk.Label(self.root, text="Add another truck below:")
        top_label.grid(row=0, column=0, padx=10, pady=10)

        def add_truck():
            truck_file = filedialog.askopenfilename(title="Choose file to add truck:: ", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*")))
            if truck_file == '':
                messagebox.showerror("Error", "File not selected. Try again.")
            truck_name = simpledialog.askstring("Truck Name", "Enter the name of the truck:")
            truck_data = self.manager.format_data(truck_file)
            self.manager.trucks[truck_name] = truck_data
            self.truck_GUI()
        
        def remove_truck():
            for chosen_truck in self.chosen_trucks_name:
                del self.manager.trucks[chosen_truck]
            self.truck_GUI()
        
        self.add_button = ttk.Button(self.root, text="Add Truck", command=add_truck)
        self.add_button.grid(row=1, column=0, padx=10, pady=10)
        self.remove_button = ttk.Button(self.root, text="Remove Truck", command=remove_truck)
        self.remove_button.grid(row=2, column=0, padx=10, pady=10)


    def param_GUI(self):
        if hasattr(self, 'param_label'):
            self.param_label.destroy()
            self.param_drop.destroy()   

        self.param_label = ttk.Label(self.root, text="Select Vision Parameter:")
        self.param_label.grid(row=0, column=2, padx=10, pady=10)
       
        self.selected_param = tk.StringVar()
        if self.usable_params:
            self.selected_param.set(self.usable_params[0])
        else:
            self.selected_param.set("No Params Available")

        self.param_drop = ttk.OptionMenu(self.root, self.selected_param, self.selected_param.get(), *self.usable_params)
        self.param_drop.grid(row=1, column=2, padx=10, pady=10)
    
    def plot_GUI(self):
        def plot_GUIside():
            param = self.selected_param.get()
            selected_trucks = []
            selected_trucks_data = []
            for key, var in self.truck_checkboxes_val.items():
                if var.get():
                    if key == 'all':
                        selected_trucks = self.manager.trucks.keys()
                        selected_trucks_data = self.manager.trucks.values()
                        break
                    else:
                        selected_trucks.append(key)
                        selected_trucks_data.append(self.manager.trucks[key])
                        
            self.manager.plot(param,selected_trucks_data,selected_trucks)

        self.plot_button = ttk.Button(self.root, text="Plot", command=plot_GUIside)
        self.plot_button.grid(row=2, column=2, padx=10, pady=10)

        self.pdf_label = ttk.Label(self.root, text="Saved PDF Open on Graph Close")
        self.pdf_label.grid(row=3, column=2, padx=10, pady=10 )

        def setoption():
            self.manager.option = self.opencheck_val.get()

        self.opencheck_val = tk.BooleanVar(value=False)
        self.opencheck = ttk.Checkbutton(self.root, text="Yes",variable=self.opencheck_val, onvalue=True, offvalue=False, command=setoption)
        self.opencheck.grid(row=4, column=2, padx=10, pady=10)
        
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = GUIManager(root)
        sv_ttk.set_theme("dark")
        root.mainloop()
    except Exception as e:
        import traceback
        import sys
        print("An error occurred:")
        traceback.print_exc()
        input("Press Enter to close...")        
    