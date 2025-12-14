"""
PhotoSorter

A GUI application that allows the user to:
- Select a source folder containing files of any type
- Select a destination folder
- Automatically sort and copy files into subfolders based on
  the date they were last modified (Year / Year_Month_Day)

The program uses CustomTkinter for the GUI and stores user
appearance preferences using a pickle file.
"""

import tkinter as Tk
import customtkinter as cTk
from PIL import Image
import os
import sys
import time
import shutil
import pickle

# Ensure the working directory is the same as this script
os.chdir(os.path.dirname(__file__))


# ---------------------------------------------------------------------
# FILE DATA COLLECTION
# ---------------------------------------------------------------------
def getAllOriginData(startPoint):
    """
    Collects file paths and modification dates from the given directory.

    Parameters:
        startPoint (str): Path to the folder containing the files

    Returns:
        filesList (list[str]): Full file paths
        timesList (list[str]): Dates in YYYY_MM_DD format
        years (list[str]): Year extracted from each date
    """
    allDirectories = os.listdir(startPoint)

    filesList = []
    timesList = []
    years = []

    for file in allDirectories:
        if os.path.isfile(file):
            path = os.path.join(file)
            last_modified_time = time.gmtime(os.path.getmtime(path))

            # Store date as "YYYY_MM_DD"
            timesList.append(
                f"{last_modified_time.tm_year}_"
                f"{last_modified_time.tm_mon}_"
                f"{last_modified_time.tm_mday}"
            )
            filesList.append(path)

    # Extract year from each date string
    for date in timesList:
        years.append(date.split("_")[0])

    return filesList, timesList, years


# ---------------------------------------------------------------------
# FILE COPYING + PROGRESS WINDOW
# ---------------------------------------------------------------------
def fillFiles(fileData, destination, master):
    """
    Copies files into year/date folders while displaying a progress bar.

    Parameters:
        fileData (list): [filesList, datesList, yearsList]
        destination (str): Destination directory
        master (CTk): Parent window
    """
    # Progress window
    bar = cTk.CTkToplevel(master)
    bar.title("Loading")
    bar.geometry("500x240")
    bar.transient(master)
    bar.grab_set()

    numberOfFiles = len(fileData[0])

    progressBar = cTk.CTkProgressBar(bar, orientation="horizontal")
    progressBar.set(0)
    progressBar.pack(pady=50)

    finishedLabel = cTk.CTkLabel(bar, text="All Done!")
    okayButton = cTk.CTkButton(
        bar,
        text="Okay",
        command=lambda: (os.startfile(destination), bar.destroy())
    )

    counter = 0

    def step():
        """
        Copies one file per call and updates the progress bar.
        Scheduled using Tkinter's after() to avoid freezing the UI.
        """
        nonlocal counter

        if counter >= numberOfFiles:
            progressBar.set(1)
            finishedLabel.pack(pady=10)
            okayButton.pack(pady=10)
            return

        year = fileData[2][counter]
        date = fileData[1][counter]
        src = fileData[0][counter]

        # Create year/date folders if they don't exist
        year_dir = os.path.join(destination, year)
        date_dir = os.path.join(year_dir, date)
        os.makedirs(date_dir, exist_ok=True)

        # Copy file
        shutil.copy(src, date_dir)

        progressBar.set((counter + 1) / numberOfFiles)
        counter += 1

        bar.after(1, step)

    step()
    bar.wait_window()


# ---------------------------------------------------------------------
# FILE SORTING ENTRY POINT
# ---------------------------------------------------------------------
def run(start, end):
    """
    Starts the file sorting process.

    Parameters:
        start (str): Source directory
        end (str): Destination directory
    """
    os.chdir(start)
    filesList, datesList, yearsList = getAllOriginData(start)
    fillFiles([filesList, datesList, yearsList], end, master=app)


# ---------------------------------------------------------------------
# FOLDER SELECTION CALLBACKS
# ---------------------------------------------------------------------
def changeOriginFolder():
    """Updates the origin folder button text."""
    path = Tk.filedialog.askdirectory(title='Select')
    if path:
        originButton.configure(text=path)


def changeDestinationFolder():
    """Updates the destination folder button text."""
    path = Tk.filedialog.askdirectory(title='Select')
    if path:
        destinationButton.configure(text=path)


def pathNotSelected():
    """
    Displays an error window if the user tries to run the program
    without selecting both folders.
    """
    error = cTk.CTkToplevel(master=app)
    error.geometry("300x200")
    error.title("Error")

    cTk.CTkLabel(
        error,
        text="You did not select a path"
    ).pack(pady=45)

    cTk.CTkButton(
        error,
        text="Okay",
        command=error.destroy
    ).pack(pady=10)

    error.attributes('-topmost', 'true')
    error.grab_set()
    error.wait_window()


# ---------------------------------------------------------------------
# MAIN GUI
# ---------------------------------------------------------------------
def main():
    """
    Creates the main GUI, including:
    - Folder selection interface
    - Settings tab for appearance mode
    - Run button to start sorting
    """

    def done():
        """
        Triggered when the user clicks 'Done'.
        Validates input and starts the sorting process.
        """
        if destinationButton.cget('text') == 'Select' or originButton.cget('text') == 'Select':
            pathNotSelected()
        else:
            app.withdraw()
            run(originButton.cget("text"), destinationButton.cget("text"))
            app.destroy()

    # Load appearance settings
    cTk.set_appearance_mode(loadData('Apperence'))
    cTk.set_default_color_theme("dark-blue")

    global app
    app = cTk.CTk()
    app.geometry("975x280")
    app.title("Photo Sorter")
    app.resizable(False, False)

    # Tab view
    tabview = cTk.CTkTabview(app, fg_color=loadData('tabColor'))
    tabview.pack(padx=20, pady=10)

    tabview.add("Main")
    tabview.add("Settings")
    tabview.set("Main")

    # ---------------- SETTINGS TAB ----------------
    frameSettingsLeft = cTk.CTkFrame(tabview.tab("Settings"), width=300, height=150)
    frameSettingsLeft.grid(row=0, column=0, pady=20)
    frameSettingsLeft.pack_propagate(0)

    cTk.CTkLabel(
        frameSettingsLeft,
        text="Set your appearance:"
    ).pack(pady=5)

    def changeTheme(choice):
        """Changes and stores the UI theme."""
        cTk.set_appearance_mode(choice)

        if choice == 'Dark':
            tabview.configure(fg_color="#1a1a1a")
            storeData('tabColor', "#1a1a1a")
        elif choice == 'Light':
            tabview.configure(fg_color="#f2f2f2")
            storeData('tabColor', "#f2f2f2")

        storeData('Apperence', choice)

    apperenceMode = cTk.CTkComboBox(
        frameSettingsLeft,
        values=['Dark', 'Light'],
        command=changeTheme
    )
    apperenceMode.set(loadData('Apperence'))
    apperenceMode.pack(pady=10)

    # ---------------- MAIN TAB ----------------
    frameOrigin = cTk.CTkFrame(tabview.tab("Main"), width=300, height=150)
    frameOrigin.grid(row=0, column=0, padx=5, pady=10)
    frameOrigin.pack_propagate(0)

    frameDestination = cTk.CTkFrame(tabview.tab("Main"), width=300, height=150)
    frameDestination.grid(row=0, column=2, padx=10, pady=10)
    frameDestination.pack_propagate(0)

    frameDone = cTk.CTkFrame(tabview.tab("Main"), height=150)
    frameDone.grid(row=0, column=4, padx=5, pady=10)
    frameDone.pack_propagate(0)

    # Origin frame
    imageSize = 50
    leftImage = cTk.CTkImage(
        Image.open('picture_White.png'),
        Image.open('picture_White.png'),
        size=(imageSize, imageSize)
    )
    cTk.CTkLabel(frameOrigin, text="", image=leftImage).pack(pady=10)

    global originButton
    originButton = cTk.CTkButton(
        frameOrigin,
        text="Select",
        corner_radius=10,
        command=changeOriginFolder
    )
    originButton.pack(pady=10)

    # Arrows
    arrowImage = cTk.CTkImage(
        Image.open('arrow_White.png'),
        Image.open('arrow_White.png'),
        size=(30, 30)
    )
    cTk.CTkLabel(tabview.tab("Main"), image=arrowImage, text="").grid(row=0, column=1)
    cTk.CTkLabel(tabview.tab("Main"), image=arrowImage, text="").grid(row=0, column=3)

    # Destination frame
    middleImage = cTk.CTkImage(
        Image.open('folder_White.png'),
        Image.open('folder_White.png'),
        size=(imageSize, imageSize)
    )
    cTk.CTkLabel(frameDestination, text="", image=middleImage).pack(pady=10)

    global destinationButton
    destinationButton = cTk.CTkButton(
        frameDestination,
        text="Select",
        corner_radius=10,
        command=changeDestinationFolder
    )
    destinationButton.pack(pady=10)

    # Done button
    cTk.CTkButton(
        frameDone,
        text="Done",
        corner_radius=10,
        command=done
    ).place(relx=0.5, rely=0.5, anchor=Tk.CENTER)

    app.mainloop()


# ---------------------------------------------------------------------
# SETTINGS STORAGE
# ---------------------------------------------------------------------
import os, sys, pickle, shutil

APP_NAME = "PhotoSorter"

def bundled_path(rel):
    """Read-only path inside the bundle (works for dev + PyInstaller)."""
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, rel)
    return os.path.join(os.path.abspath("."), rel)

def user_data_path(filename):
    """Writable per-user settings location."""
    appdata = os.environ.get("APPDATA")  # Windows Roaming AppData
    folder = os.path.join(appdata, APP_NAME)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, filename)

def settings_path():
    """Ensure a writable settings file exists, seeded from bundled default."""
    dest = user_data_path("Photo_Sorter_Setting.pkl")
    if not os.path.exists(dest):
        shutil.copy2(bundled_path("Photo_Sorter_Setting.pkl"), dest)
    return dest

def storeData(whatChange, changeInto):
    dataFile = settings_path()
    with open(dataFile, "rb") as f:
        d = pickle.load(f)
    d[whatChange] = changeInto
    with open(dataFile, "wb") as f:
        pickle.dump(d, f)

def loadData(neededData):
    dataFile = settings_path()
    with open(dataFile, "rb") as f:
        d = pickle.load(f)
    return d[neededData]


if __name__ == "__main__":
    main()


