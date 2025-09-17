import os
import stat
import tkinter as tk
from tkinter import ttk
from datetime import datetime
import sqlite3
from busynessCalc import BusynessCalc
from libRoom import getFloordata
import re

# Set database path and restrict permissions
db_path = "bizzell_db.sqlite"  
if os.path.exists(db_path):
    os.chmod(db_path, stat.S_IRUSR | stat.S_IWUSR)  # Set permissions to read/write for the owner only

# Function to update the GUI with dynamic colors based on busyness levels
def update_busyness_display():
    if date_entry.get() == '' or time_entry.get() == '':
        time_error['text'] = "Please enter a time"
        return

    # Get the entered date and time from the entry fields
    entered_date = date_entry.get()
    entered_time = time_entry.get()

    # Combine the entered date and time into a single string
    entered_datetime_str = f"{entered_date} {entered_time}"

    # Regex for date and time format
    # Enhances security against SQL injections via the date and time text boxes
    pattern = r'^(0[1-9]|1[0-2])/([0-2][0-9]|3[01])/(\d{2})\s(0[1-9]|1[0-2]):[0-5][0-9]\s?(AM|PM|am|pm)$'
    if not re.fullmatch(pattern, entered_datetime_str):
        time_error['text'] = "Please enter in the format Date - MM/DD/YY, Time - HH:MM AM/PM/am/pm"
        entered_datetime_str = ""
        return

    # Parse the entered date and time
    entered_datetime = datetime.strptime(entered_datetime_str, '%m/%d/%y %I:%M %p')

    # Variable for time NOW, used for time and date input error
    now = datetime.now().replace(microsecond = 0, second = 0)

    # Fetch busyness data
    if entered_datetime > now:
        busyness_data = BusynessCalc.getFutLevels(entered_datetime)
    elif abs((entered_datetime - now).total_seconds()) <= 3:
        busyness_data = BusynessCalc.getCurLevels()
    else:
        time_error['text'] = "Please either input the time now or a time in the future"
        return

    # Ensure there is data to process
    if not busyness_data or len(busyness_data) != len(busyness_levels):
        print("Mismatch in busyness data length or invalid data.")
        return

    for i, unrounded_busyness in enumerate(busyness_data):
        if i < len(busyness_levels):  # Prevent index errors
            busyness = round(unrounded_busyness, 1)
            busyness_label = busyness_levels[len(busyness_levels) - i - 1][1]  # Get the corresponding label
            busyness_label['text'] = busyness  # Update label text
            text_color = "white"

            # Determine the color based on busyness levels
            if busyness < 20:
                color = "green"
            elif busyness < 40:
                color = "yellow"
                text_color = "black"
            elif busyness < 60:
                color = "orange"
            elif busyness < 80:
                color = "red"
            elif busyness <= 100:
                color = "dark red"
            else:
                color = "gray"  # Fallback color for unexpected values

            busyness_label['bg'] = color  # Set the background color
            busyness_label['fg'] = text_color
            busyness_label['text'] = str(busyness) + "% full"
            time_error['text'] = ""

    # Loops through study room tuple array and calls data from room scraper
    for sfloor in study_room_data:
        count = 2
        if getFloordata(count):
            study_room_data[sfloor]['text'] = "Available"
            study_room_data[sfloor]['fg'] = "white"
            study_room_data[sfloor]['bg'] = "green"
        else:
            study_room_data[sfloor]['text'] = "Not Available"
            study_room_data[sfloor]['fg'] = "white"
            study_room_data[sfloor]['bg'] = "red"
        count = count - 1

    # Force GUI to update
    root.update_idletasks()


# Function to update time to 'now'
def set_time_now():
    current_time = datetime.now()
    date_entry.delete(0, tk.END)
    date_entry.insert(0, current_time.strftime('%m/%d/%y'))
    time_entry.delete(0, tk.END)
    time_entry.insert(0, current_time.strftime('%I:%M %p'))
    update_busyness_display()


# Create main window
root = tk.Tk()
root.title("Bizzell Bizzyness Tracker")
root.geometry("600x500")
root.config(bg="black")

# Frame for busyness levels
busy_frame = tk.LabelFrame(root, text="Busyness Levels", fg="white", bg="black", padx=5, pady=5)
busy_frame.pack(pady=10, padx=10, fill="x")

# Study room detail frame
study_room = tk.LabelFrame(root, fg="white", bg="black")
study_room.pack(pady=10, padx=10, fill="x")

# Placeholder data for busyness levels (initial state)
busyness_levels = [
    ("Floor 5", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")),
    ("Floor 4", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")),
    ("Floor 3", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")),
    ("Floor 2", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")),
    ("Floor 1", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")),
    ("Floor LL1", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")),
    ("Floor LL2", tk.Label(busy_frame, text="Loading...", fg="white", bg="gray"))
]

study_room_data = {
    "Floor 4": tk.Label(busy_frame, text="Loading...", fg="white", bg="gray"),
    "Floor 3": tk.Label(busy_frame, text="Loading...", fg="white", bg="gray"),
    "Floor LL1": tk.Label(busy_frame, text="Loading...", fg="white", bg="gray")
}

# Create table for busyness levels and study room availability
for i, (floor, label) in enumerate(busyness_levels):
    # Place busyness label
    tk.Label(busy_frame, text=floor, fg="white", bg="black").grid(row=i, column=0, padx=10, pady=5)
    label.grid(row=i, column=1, padx=10, pady=5)
           
    # Place study room availability next to the busyness label for Floor 4, Floor 3, and LL1
    if floor in study_room_data:
        tk.Label(busy_frame, text=f"{floor} Study Room Availability", fg="white", bg="black").grid(row=i, column=2,
                                                                                                   padx=10, pady=5)
        study_room_data[floor].grid(row=i, column=3, padx=10, pady=5)
 

# Frame for time entry
time_frame = tk.LabelFrame(root, text="Estimating levels for the OU Bizzell Memorial Library", fg="white", bg="black",
                           padx=5, pady=5)
time_frame.pack(pady=10, padx=10, fill="x")

time_detail_frame = tk.LabelFrame(time_frame, fg="white", bg="black")
time_detail_frame.pack(pady=10, padx=10, fill="x")

# Time Entry Widgets
tk.Label(time_detail_frame, text="Date:", fg="white", bg="black").grid(row=0, column=0, padx=5, pady=5)
date_entry = tk.Entry(time_detail_frame)
date_entry.grid(row=0, column=1, padx=5, pady=5)
date_entry.insert(0, "Format: MM/DD/YY")

tk.Label(time_detail_frame, text="Time:", fg="white", bg="black").grid(row=0, column=2, padx=5, pady=5)
time_entry = tk.Entry(time_detail_frame)
time_entry.grid(row=0, column=3, padx=5, pady=5)
time_entry.insert(0, "Format: xx:xx AM/PM")

# Button to set the current time
now_button = tk.Button(time_detail_frame, text="Now", command=set_time_now)
now_button.grid(row=0, column=4, padx=10, pady=5)

# Button to manually refresh the busyness data
refresh_button = tk.Button(root, text="Refresh Busyness Levels", command=update_busyness_display)
refresh_button.pack(pady=10)

# Label that displays error messages that help user in inputing correctly formatted dates and times
time_error = tk.Label(time_frame, text="", fg="white", bg="black")
time_error.pack(anchor=tk.W)

# Notice that this app is an ESTIMATE
note = tk.Label(root, text="*The Bizyness Tracker is an ESTIMATE, actual busyness levels may vary.",
                fg="white", bg="black", padx=5, pady=5)
note.pack(anchor=tk.SE)

# Note about study room availability
studyNote = tk.Label(busy_frame, text="*Note that study room availability only depicts current estimates", fg="white", bg="black")
studyNote.grid(row=0, column=2, columnspan=2, padx=10, pady=5)

# Start Tkinter event loop
root.mainloop()
