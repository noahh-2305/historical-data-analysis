# HistoricalDatabaseRunningFile
# Created by Noah Hickman

# this acts as the only file the user will need to run in order to generate historical data comparison (apart from the .txt file formatter)

# all the imported libraries you'll need
import webbrowser
import tkinter as tk
from tkinter import ttk,filedialog
import sv_ttk
import pandas as pd
import os
import traceback

from pypdf import PdfWriter
from tkinter import messagebox
from tkinter import *
from datetime import datetime
from matplotlib.backends.backend_pdf import PdfPages
from HistoricalDataFunctions import standard_graph_creator_general_specific,standard_graph_creator_general,dataset_formatter,row_order,SVAT_rows,EPA27_rows,readpickle,writepickle,chosen_comparison,standard_graph_creator_regen,standard_graph_creator_regen_specific,add_data,chosen_database,given_databases,datasets,labels, input_data_name,multi_parameter_graph

#-------------------------------------------pop up window functions------------------------------------------------------
print("Running file starting...")  # Checkpoint 1

r_order =[]
# The getfilenames function will set the variables ds_filename and ls_filename to their needed values based on what database is chosen, which are accessed throughout the rest of the code
# ds_filename and ls_filename are the filenames for each dataset and label set respectively
def getfilenames():
    ds_filename, ls_filename = "",""
    for a, val in chosen_database.items():
        if a == "P6700":
            ds_filename, ls_filename = 'P6700datasets.pkl','P6700labels.pkl'
        elif a == "CARB24 PH1":
            ds_filename, ls_filename = 'CARB24PH1datasets.pkl','CARB24PH1labels.pkl'
        elif a == "CARB24 PH2":
            ds_filename, ls_filename = 'CARB24PH2datasets.pkl','CARB24PH2labels.pkl'
        elif a == "EPA27":
            ds_filename, ls_filename = 'EPA27datasets.pkl','EPA27labels.pkl'
        elif a == "SVAT":
            ds_filename, ls_filename = 'SVATdatasets.pkl','SVATlabels.pkl'
        else:
            ds_filename, ls_filename = 'MV2datasets.pkl','MV2labels.pkl'
    return(ds_filename,ls_filename)

# The Add Dataset function allows for the addition of datasets into the historical database
# input_data is the input data file from the user 
# datasetname holds the user input label name for the truck
# ds and ls will hold each dataset and label set
def adddataset(event=None):
    global input_data
    input_data = file_path
    input_data_name = newname.get()
    ds_filename, ls_filename = getfilenames()
    for keys, vals in chosen_database.items():
        ds, ls=chosen_database[keys][0]
    add_data(ds,ls,input_data,input_data_name,ds_filename,ls_filename)

# Saved_selections is used to save the database checkbox clicks, where they will continually be blacked out as the previous input is saved, ensuring the screen functions properly
saved_selections = {key: False for key in given_databases}

# The Specific Truck function creates a check box screen that allows for specific truck selection
# chosen_comparison is a dictionary that holds the chosen trucks from the database for comparison
# checkboxes_val is a dictionary that holds the boolean values of all the checkboxes
# window2 is another tkinter window that is created outside the main window 
# chosen_labels is a pandas series that holds the labels(names) of each chosen truck
# check_button is the variable that creates each actual check_button
# b1 and b2 are again, just continue and back buttons
def specifictruck (event=None):
    global chosen_comparison

    for keys, value in chosen_database.items():
        given_datasets, given_labels=chosen_database[keys][0]
    chosen_labels = pd.Series(dtype=object)

    checkboxes_val = {}

    window2 = tk.Toplevel()
    window2.title("Dataset Selection")

    # The Cont function works to continue the code if the continue button is pressed, assigning the chosen trucks to the chosen_comparison dictionary, to be sent to the functions file
    # chosen_datasets is a list that holds all the datasets to be used in data analysis, taken from the given_datasets list, accessed by the chosen_labels
    def cont():
        nonlocal chosen_labels
        global chosen_comparison

        getvar()

        chosen_comparison.clear()
        chosen_datasets = []
        for a,b in enumerate(given_labels):
            if b in chosen_labels.values:
                idx = a
                chosen_datasets.append(given_datasets[idx])

        for dataset, label in zip(chosen_datasets, chosen_labels):
            chosen_comparison[label] = dataset  

        window2.destroy()
        takein()

    # The getvar function works to find the user's selection, by detecting true boolean values, and assigning them to the chosen_labels series
    def getvar():
        nonlocal chosen_labels
        selection = [label for label, var in checkboxes_val.items() if var.get()]
        # checkboxes_val.items gets the dictionary values of each available value
        # label for label, var will return the dictionary label, not the pure boolean value
        # var.get() will report if the boolean value is true or false, with true being used, false not being used
        chosen_labels = pd.Series(selection, dtype=object)


    for val in given_labels:
        checkboxes_val[val] = tk.BooleanVar()
        check_button = ttk.Checkbutton(window2, text=val, variable=checkboxes_val[val], onvalue=True, offvalue=False, command=getvar)
        check_button.grid(row=given_labels.index(val), column=0)

    b1 = ttk.Button(window2, text="Continue", command= cont)
    b1.grid(row=len(given_labels), column=0)
    b2 = ttk.Button(window2, text="Back", command = window2.destroy)
    b2.grid(row=len(given_labels)+1, column=0)

    window2.mainloop()

# The Removepopup function serves to allow the removal of datasets from the historical databases as needed, directly from UI, no need for coding
# window4 is another tkinter window that is created outside the main window
# remove_given_datasets, colors, and remove_given_labels are the variables that hold the given datasets and labels (names of the trucks) that can be removed from the database (has the color as well, colors will be auto generated in a later build)
# remove_checkboxes_val is a dictionary that will hold the boolean values of the checkboxes as they are selected or deselected
# remove_chosen_labes is a series that holds the labels(trucks) that user designates for remove using the UI input
def removepopup():
    window4 = tk.Toplevel()
    window4.title("Remove datasets from database")

    remove_given_datasets, remove_given_labels =[],[]
    ds_filename, ls_filename = getfilenames()
    for keys, value in chosen_database.items():
        remove_given_datasets, remove_given_labels=chosen_database[keys][0]
    remove_checkboxes_val = {}
    remove_chosen_labels = pd.Series(dtype=object)

    # The Cont_remove function works when the continue button is pressed, taking the labels designated for removal, taking them out of the database, and rewriting the long-term storage .pkl file
    def cont_remove():
        global given_databases
        for a in remove_chosen_labels:
            if a in remove_given_labels:
                idx = remove_given_labels.index(a)
                del remove_given_labels[idx]
                del remove_given_datasets[idx]
                writepickle(remove_given_datasets,remove_given_labels,ds_filename,ls_filename)

                given_databases = {"CARB24 PH1" : [readpickle('CARB24PH1datasets.pkl','CARB24PH1labels.pkl')],"CARB24 PH2" : [readpickle('CARB24PH2datasets.pkl','CARB24PH2labels.pkl')], "EPA27" : [readpickle('EPA27datasets.pkl','EPA27labels.pkl')],
                    "P6700" : [readpickle('P6700datasets.pkl','P6700labels.pkl')] , "SVAT" : [readpickle('SVATdatasets.pkl','SVATlabels.pkl')], "MV2" : [readpickle('MV2datasets.pkl','MV2labels.pkl')]}
                for name,var in chosen_database.items():
                        chosen_database[name] = given_databases[name]
                print("File successfully removed from the database.")
        window4.destroy()
    
    # The getvar function works to find the user's selection, by detecting true boolean values, and assigning them to the remove_chosen_labels series
    def getvar():
        nonlocal remove_chosen_labels
        selection = [label for label, var in remove_checkboxes_val.items() if var.get()]
        remove_chosen_labels = pd.Series(selection, dtype=object)

    for val in remove_given_labels:
        remove_checkboxes_val[val] = tk.BooleanVar()
        check_button = ttk.Checkbutton(window4, text=val, variable=remove_checkboxes_val[val], onvalue=True, offvalue=False, command=getvar)
        check_button.grid(row=remove_given_labels.index(val), column=0)

    b1 = ttk.Button(window4, text="Continue", command=cont_remove)
    b1.grid(row=len(remove_given_labels), column=0)
    b2 = ttk.Button(window4, text="Back", command = window4.destroy)
    b2.grid(row=len(remove_given_labels)+1, column=0)

# The showtrucks function works by taking in the dictionary values of the chosen_database and printing then as tkinter labels, allowing the user to check current database trucks
# window5 is another tkinter window that is created outside the main window 
def showtrucks():
    window5 = tk.Toplevel()
    window5.title("All Trucks Currently in Database")

    for name, var in chosen_database.items():
        datasets, labels=chosen_database[name][0]
    for a,b in enumerate(labels):
        truck = ttk.Label(window5, text = labels[a])
        truck.grid(column = 0, row = a)

# The changefiletoadd function works by using a file directory dialog popup, taking in the file input, and setting that input to the file_path variable
# file_path is a StringVar() that holds the string of the file path
def changefiletoadd():
    global file_path
    file_path = filedialog.askopenfilename(title="Choose your working file (data to compare AGAINST database):: ", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))) 
    if file_path == '':
            messagebox.showerror("Error", "File not selected. Try again.")
            return

# the takein function acts as the function used when the continue button is pressed or the enter key is pressed, effectively controlling the GUI output and taking in the input user data
# add, remove, general, regen, specific, & entire are all buttons for their respective functions 
# desc1, desc2, add_name_desc, and top_window_txt are all labels that are placed on the UI to explain each window
# add_name is the text box for adding a name for each truck
def takein(event=None):
    global current_question, drop, top_window_txt, input_data, input_parameter, file_path, desc1,desc2, general, regen,add,specific,entire,remove,input_data_name,add_name,add_name_desc,spacer,show,b1,b2,change_datafile
    # the function will go through the different values of current_question, with a higher current_question value signalling you are further in the GUI window process
    # each conditional simply updates the screen as needed with new buttons, drop downs, etc.
    if current_question == 0:

        b1.grid_remove()
        b2.grid_remove()
        for key, val in database_check_button.items():
            database_check_button[key].grid_remove()
        
        b1 = ttk.Button(window, text="Continue", command=takein)
        b1.grid(column=0, row=4)
        b2.grid(column=0,row=5)
        add_name_desc = ttk.Label(window, text="Type a name for the data (Truckname.date(use slashes).softwarelevel.enginetype):: ")
        add_name_desc.grid(column=0, row=2)
        add_name = ttk.Entry(window,textvariable=newname, state="normal")
        add_name.grid(column=0,row=3)
        add_name.insert(0, os.path.basename(file_path)) # Insert "Initial Name" at the beginning
        window.lift()
        window.focus_force()  # Force focus on the main window
        window.after(100, lambda: add_name.focus_set()) 
        spacer = ttk.Label(window, text="-------------------------------------------------------------------------------------------------------------------------")
        spacer.grid(column=0, row=7)
        desc1 = ttk.Label(window, text="Click *Add* button after file selection/naming to add data to selected database \nClick *Remove* to remove any data from the database if needed")
        desc1.grid(column=0, row=8)
        add = ttk.Button(window, text="Add", command=adddataset)
        add.grid(column=0, row=9)
        remove = ttk.Button(window, text="Remove", command=removepopup)
        remove.grid(column=0, row=10)
        change_datafile = ttk.Button(window, text="Change File", command=changefiletoadd)
        change_datafile.grid(column=0, row=11)
        show = ttk.Button(window, text="Show Current Trucks", command=showtrucks)
        show.grid(column=0, row=12)

    elif current_question == 1:
        # after file selection, goes from file selection to the data parameter selection screen
        input_data = file_path
        input_data_name = newname.get()
        if input_data_name == '':
            messagebox.showerror("Error", "Please type a name. Try again.")
            return

        desc1.grid_remove()
        add.grid_remove()
        remove.grid_remove()
        add_name.grid_remove()
        add_name_desc.grid_remove()
        spacer.grid_remove()
        change_datafile.grid_remove()
        show.grid_remove()

        loaded_data = dataset_formatter(input_data,r_order)
        row_prompt = ["all","multi"] + loaded_data.columns.tolist()
        drop = OptionMenu(window, clicked,*row_prompt)
        clicked.set(row_prompt[0])
        drop.grid(column=0, row=2)
        desc2= ttk.Label(window, text="All generates graphs for all input parameters, multi generates a single graph with commonly used regen parameters")
        desc2.grid(column=0, row=1)
        b1.grid_remove()
        b2.grid_remove()
        b1.grid(column=0,row=3)
        b2.grid(column=0,row=4)
        window.update_idletasks()

    elif current_question == 2:
        # after data parameter selection, goes from data parameter selection to the graph type selection screen
        input_parameter = clicked.get()
        
        drop.grid_forget()
        desc2.grid_forget()

        general = ttk.Button(window, text="General", command=lambda:[takein(), set_text1("general")])
        regen = ttk.Button(window, text="Regen", command=lambda: [takein(), set_text1("regen")])
        general.grid(column=0, row=1)
        regen.grid(column=0, row=2)
        b1.grid_remove()
    
    elif current_question == 3:
        general.grid_remove()
        regen.grid_remove()

        specific = ttk.Button(window, text="Specific", command=lambda: [specifictruck(), set_text2("specific")])
        entire = ttk.Button(window, text="Entire", command=lambda: [takein(), set_text2("entire")])
        specific.grid(column=0, row=1)
        entire.grid(column=0, row=2)
    
    elif current_question == 4:
        # closes the window after the graph selection screen
        window.destroy()
        return
        

    # adds to the current_question counter to signal the window has been updated, and the top_window_txt is regenerated
    current_question +=1
    top_window_txt.grid_forget()
    if current_question < len(top_window_txt_list):
        top_window_txt = ttk.Label(window, text=top_window_txt_list[current_question])
    top_window_txt.grid(column=0, row=0, sticky='nsew',pady=2)
    window.geometry("")

# the goback function is essentially the reverse of takein, it updates the window and get rid of user input if the back button is pressed
# add, remove, general, regen, specific, & entire are all buttons for their respective functions 
# desc1, desc2, add_name_desc, and top_window_txt are all labels that are placed on the UI to explain each window
# add_name is the text box for adding a name for each truck
def goback(event=None):
    global current_question, drop, top_window_txt, input_data, input_parameter, desc1,desc2, general, regen, add, specific,entire,remove, add_name,add_name_desc, spacer,show,b1,b2,change_datafile
    # starts by immediately dropping the current_question value to signal we are going backwards
    current_question -= 1
    top_window_txt.grid_forget()
    top_window_txt = ttk.Label(window, text=top_window_txt_list[current_question])
    top_window_txt.grid(column=0, row=0, sticky='nsew',pady=2)
    #label.config(text=labels_text[current_question])
    
    # conditionals go through the different window screens
    if current_question == 0:
        add.grid_remove()
        desc1.grid_remove()
        remove.grid_remove()
        add_name_desc.grid_remove()
        add_name.grid_remove()
        spacer.grid_remove()
        b1.grid_remove()
        b2.grid_remove()
        change_datafile.grid_remove()
        show.grid_remove()

        for idx, (key, val) in enumerate(given_databases.items()):
            database_checkboxes_val[key] = tk.BooleanVar(value=saved_selections[key])
            database_check_button[key] = ttk.Checkbutton(window, text=key, variable=database_checkboxes_val[key], onvalue=True, offvalue=False, command=lambda:[cb_on_off()])
            database_check_button[key].grid(row=idx+1, column=0)
        cb_on_off()
        b1 = ttk.Button(window, text="Continue", command=cont_database)
        b1.grid(column=0,row=len(given_databases)+1)
        b2.grid(column=0,row=len(given_databases)+2)
        window.geometry("")

    elif current_question == 1:
        drop.grid_remove()
        desc2.grid_remove()
        b1.grid_remove()
        b2.grid_remove()
    
        b1 = ttk.Button(window, text="Continue", command=takein)
        b1.grid(column=0, row=4)
        b2.grid(column=0,row=5)

        add_name_desc = ttk.Label(window, text="Type a name for the data (Truckname.date(use slashes).softwarelevel.enginetype):: ")
        add_name_desc.grid(column=0, row=2)
        add_name = ttk.Entry(window,textvariable=newname, state="normal")
        add_name.grid(column=0,row=3)
        add_name.insert(0, os.path.basename(file_path))
        window.lift()
        window.focus_force()  # Force focus on the main window
        window.after(100, lambda: add_name.focus_set()) 
        spacer = ttk.Label(window, text="-------------------------------------------------------------------------------------------------------------------------")
        spacer.grid(column=0, row=7)
        desc1 = ttk.Label(window, text="Click *Add* button after file selection/naming to add data to selected database \nClick *Remove* to remove any data from the database if needed")
        desc1.grid(column=0, row=8)
        add = ttk.Button(window, text="Add", command=adddataset)
        add.grid(column=0, row=9)
        remove = ttk.Button(window, text="Remove", command=removepopup)
        remove.grid(column=0, row=10)
        change_datafile = ttk.Button(window, text="Change File To Add", command=changefiletoadd)
        change_datafile.grid(column=0, row=11)
        show = ttk.Button(window, text="Show Current Trucks", command=showtrucks)
        show.grid(column=0, row=12)


    elif current_question == 2:
        regen.grid_remove()
        general.grid_remove()
        loaded_data = dataset_formatter(input_data,r_order)
        row_prompt = ["all","multi"] + loaded_data.columns.tolist()
        drop = OptionMenu(window, clicked, *row_prompt)
        clicked.set(row_prompt[0])
        drop.grid(column=0, row=2)
        desc2= tk.Label(window, text="All generates graphs for all input parameters, multi generates a single graph with commonly used regen parameters")
        desc2.grid(column=0, row=1)
        b1.grid_remove()
        b2.grid_remove()
        b1.grid(column=0,row=3)
        b2.grid(column=0,row=4)
        window.geometry("")

    elif current_question ==3:
        input_parameter = clicked.get()
        
        drop.grid_forget()
        desc2.grid_forget()
        specific.grid_forget()
        entire.grid_forget()

        general = ttk.Button(window, text="General", command=lambda:[takein(), set_text1("general")])
        regen = ttk.Button(window, text="Regen", command=lambda: [takein(), set_text1("regen")])
        general.grid(column=0, row=1)
        regen.grid(column=0, row=2)
        b1.grid_remove()
        window.geometry("")

    elif current_question <0:
        window.quit()

# These small functions simply acts on the regen and general/specific and entire buttons, by mapping the input to the choice1 or choice2 variable, which allows the proper selection of the graph type
def set_text1(text):
    global choice1
    choice1.set(text)

def set_text2(text):
    global choice2
    choice2.set(text)

#--------------------------------------------------- pop-up window creation code ----------------------------------------------------------
# window is the main window of the program
# choice1, choice2 are string variables that hold the choice for the general and regen/specific and entire buttons 
# input_parameter is the input vision parameter (or can be 'all' or 'multi')
# current_question is an int counter variable that tracks what page of the GUI window the user is at
# drop is the tkinter dropdown menu for the file pathing and parameter selection
# entry is the tkinter text box in which the user types in the root file path
# file_path, clicked are tkinter stringvars that hold the input string values for their respective purposes
# top_window_txt_list is the list that holds all of the top_window_txt options
# clicked is the string variable that holds what the user clicks
# newname is the string variable that holds the newly input name for the truck

window = tk.Tk()
window.title("Graph Generator")

choice1, file_path, clicked, current_question, files, choice2, newname = StringVar(),StringVar(), StringVar(), 0, [], StringVar(), StringVar()
file_path = ''

top_window_txt_list = ["Select your Database. Press continue when finished:: ","Name the data file, then press continue:: ", "Do you want to analyze all the data or just a specific parameter? \nSelect 'all', 'multi' or the specific parameter exactly as seen from Vision:: ",
            "Would you like to generate general(non standardized time from Vision data) \nor \nregen specific (time intervals standardized to show only from exact start to completion of regen) graphs?","Would you like to compare against specific trucks \nor \nthe entire database?"]

top_window_txt = ttk.Label(window, text=top_window_txt_list[current_question])
top_window_txt.grid(column=0, row=0, sticky = W,pady=2)


file_path = filedialog.askopenfilename(title="Choose your working file (data to compare AGAINST database):: ", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))) 
if file_path == '':
    messagebox.showerror("Error", "File not selected. Try again.")
                
#------
database_checkboxes_val = {}
database_check_button ={}

def cont_database():
    global r_order
    chosen_database.clear()
    for name,var in database_checkboxes_val.items():
        if var.get():
            chosen_database[name] = given_databases[name]
            saved_selections[name] = True
            if name == "SVAT":
                r_order.extend(SVAT_rows)
            else:
                r_order.extend(row_order)
        else:
            saved_selections[name] = False
    
    takein()


# The Cb On Off function serves to disable and turn on check boxes as needed as checkboxes are selected and deselected
# count holds the number of check boxes turned true
def cb_on_off():
    count = sum(var.get() for var in database_checkboxes_val.values())

    for key, var in database_checkboxes_val.items():
        database_check_button[key].config(state = "normal" if count < 1 or var.get() else "disabled")

for idx, (key, val) in enumerate(given_databases.items()):
    database_checkboxes_val[key] = tk.BooleanVar(value=saved_selections[key])
    database_check_button[key] = ttk.Checkbutton(window, text=key, variable=database_checkboxes_val[key], onvalue=True, offvalue=False, command=lambda:[cb_on_off()])
    database_check_button[key].grid(row=idx+1, column=0)

cb_on_off()
b1 = ttk.Button(window, text="Continue", command=cont_database)
b1.grid(row=len(given_databases)+1, column=0)


b2 = ttk.Button(window, text="Back", command=goback)
b2.grid(column=0, row=len(given_databases)+2)


sv_ttk.set_theme("dark")

for child in window.winfo_children(): 
    child.grid_configure(padx=5, pady=5)

window.bind('<Return>', takein)
window.bind('<Escape>', goback)

window.mainloop()


x_active_val = {}

#------------------------------------------------Actual Running Code---------------------------------------------
# loaded_data is the formatted version of the input_data
# row_order is a list with a set order of vision parameters, for standardization sake
# pdf is the pypdf variable that holds the all the saved figures from HistoricalDataFunctions
# i,col are both variables generated from the enumerated iterable, which holds the indices of each row and name of each row in this case
# pdf_file is a variable used to run the forloop, consisting of values from the list containing different pdf file paths
# merger is the pypdf writer variable that combines the pdfs and writes them all into one singular, viewable file

# reassigning datasets, colors, and items to be only the chosen_database items
for keys, value in chosen_database.items():
    datasets, labels= value[0]
loaded_data = dataset_formatter(input_data,r_order)
r_order = r_order[:-2] # this removes the all and multi options to make sure the row orders are just the remaining parameters

timestamp = datetime.now().strftime("%Y-%m-%d_%I%M%p")
graph_pdf_filename = f"Graph_{timestamp}.pdf"
pdf = PdfPages(graph_pdf_filename)

def pdf_merger(pdffilenames, output_prefix="DatabaseGraph"):
    merger = PdfWriter()
    for pdf_file in pdffilenames:
        merger.append(pdf_file)
    timestamp = datetime.now().strftime("%Y-%m-%d_%I%M%p")
    output_filename = f"{output_prefix}_{timestamp}.pdf"
    merger.write(output_filename)
    merger.close()
    webbrowser.open_new(output_filename)
# This massive area of conditionals goes through the users decisions and runs the necessary function as needed to plot and process the data.
if input_parameter == "" or choice1.get() == "" or choice2.get() == "":
    os._exit(0)
# first condtional checks whether the user said "all", "multi", or a specified parameter
if input_parameter == "all":
    # second conditional checks whether the user said "general" or "regen"
    if choice1.get() == "general":
        # third conditional checks whether the user said "specific" or "entire"
        if choice2.get() == "specific":
            for i, col in enumerate(r_order):
                if all(r_order[i] in df.columns for df in datasets):
                    standard_graph_creator_general_specific(r_order,i,loaded_data,input_parameter,pdf,input_data_name) # runs the general, specific graph creator on all parameters
            pdf.close()
            webbrowser.open_new(graph_pdf_filename)
        else:
            for i, col in enumerate(r_order):
                if all(r_order[i] in df.columns for df in datasets):
                    standard_graph_creator_general(r_order,i,loaded_data,input_parameter,pdf,datasets,labels,input_data_name) # runs the general, entire graph creator on all parameters
            pdf.close()
            webbrowser.open_new(graph_pdf_filename)
    else: #choice1 = "regen"
        if choice2.get() == "specific":
            for keys, value in chosen_database.items():
                datasets, labels=chosen_database[keys][0]
            for i, col in enumerate(r_order):
                if all(r_order[i] in df.columns for df in datasets):
                    standard_graph_creator_regen_specific(r_order,i,loaded_data,input_parameter,pdf,datasets,labels,input_data_name) # runs the regen, specific graph creator on all parameters
            pdf.close()
            webbrowser.open_new(graph_pdf_filename)
        else:
            for i, col in enumerate(r_order):
                if all(r_order[i] in df.columns for df in datasets):
                    standard_graph_creator_regen(r_order,i,loaded_data,input_parameter,pdf,datasets,labels,input_data_name) # runs the regen, entire graph creator on all parameters
            pdf.close()
            webbrowser.open_new(graph_pdf_filename)
elif input_parameter == "multi":
    multi_parameter_graph(loaded_data,pdf) # runs the multi parameter graph creator 
    pdf.close()
    pdf_merger([graph_pdf_filename,'DataResults.pdf'])
else:
    if choice1.get() == "general":
        if choice2.get() == "specific":
            index = r_order.index(input_parameter)
            standard_graph_creator_general_specific(r_order,index,loaded_data,input_parameter,pdf,input_data_name) # runs the general, specific graph creator on the specified parameters
            pdf.close()
            pdf_merger([graph_pdf_filename ,'Delta.pdf','DataResults.pdf'])
        else:
            index = r_order.index(input_parameter)
            standard_graph_creator_general(r_order,index,loaded_data,input_parameter,pdf,datasets,labels,input_data_name)# runs the general, entire graph creator on all parameters
            pdf.close()
            pdf_merger([graph_pdf_filename ,'Delta.pdf','DataResults.pdf'])
    else: #choice1 = "regen"
        if choice2.get() == "specific":
            index = r_order.index(input_parameter)
            standard_graph_creator_regen_specific(r_order,index,loaded_data,input_parameter,pdf,datasets,labels,input_data_name) # runs the general, specific graph creator on all parameters
            pdf.close()
            pdf_merger([graph_pdf_filename ,'Delta.pdf','DataResults.pdf'])
        else:
            index = r_order.index(input_parameter)
            standard_graph_creator_regen(r_order,index,loaded_data,input_parameter,pdf,datasets,labels,input_data_name) # runs the regen, entire graph creator on all parameters
            pdf.close()
            pdf_merger([graph_pdf_filename ,'Delta.pdf','DataResults.pdf'])