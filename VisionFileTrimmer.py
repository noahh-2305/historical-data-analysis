# Vision Export File Formatter
# Created by Noah Hickman, Powertrain Integration Co-Op 2025


import tkinter as tk
from tkinter import filedialog
from tkinter import *
import os

# the trim_txt_file function works to open the vision exported .txt file, take in all the characters, and separate the parts of the export into the parts we'll use and the parts we can remove
# filename is the function variable that holds the name of the .txt file
def trim_txt_file(filename):
    with open(filename, "r", encoding="utf-8",errors="replace") as file:
        lines = file.readlines() # taking in the vision file as a massive list of strings
    for i, line in enumerate(lines): # initial for loop takes out the beginning description in the file (unneeded for data processing)
        if "TimeStamp" in line:
            new_content = lines[i:]
            break
    for i, line in enumerate(new_content): # this gets rid of the units in the .txt file (also not needed for the data processing)
        if "Seconds" in line:
            temp1 = i
        if "-0.0" in line:
            temp2 = i
            new_content = new_content[0:temp1] + new_content[temp2:]
            break
        
    base, ext = os.path.splitext(filename)
    output_filename = f"{base}_trimmed{ext}"


    with open(output_filename, "w", encoding="utf-8") as file: # after the .txt file has been properly sliced, it is resaved to its original file name
        file.writelines(new_content)

    print(f"Vision txt file is now properly formatted.")

def runcode(filename):
    trim_txt_file(filename)

# very very simple running code, only uses a single popup dialog window to take in the name of the vision .txt file)
# datasetname is the variable we use to store the input file name
mainwindow = tk.Tk
datasetname = filedialog.askopenfilename(title="Vision File Trimmer", initialdir="~/", filetypes=(("Text files", "*.txt"), ("All files", "*.*"))) 
runcode(datasetname)

