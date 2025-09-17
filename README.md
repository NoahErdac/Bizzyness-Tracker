# Bizzyness-Tracker
C S - 3203 Software Engineering Project Bizzyness Tracker

Authors (Group J Members): 
Blake Shore, Emilio Tapia, Karan Prajapati, Luke Selby, Michael Crabb, Noah Erdachew, Samuel Posey

## Vision Statement 

For OU students who visit the Bizzell Memorial Library, The Bizzyness Tracker is an application that estimates current and future busyness levels, so you’ll know when to visit. Unlike the official library website and Google, our product can give more detailed information and can send you notifications with status updates. 

Language: Python 3.12.5

See requirements.txt for required packages. 

Components: 
- <ins>Bluetooth Detector</ins>: This is a Python script that can run on a device with Bluetooth. It will detect all nearby Bluetooth-enabled devices, such as smartphones, in order to count the number of devices in the area. This can be used to estimate the number of people in the library's area.
- <ins>Database</ins>: This will hold the records from the Bluetooth detector scans. This data will be used to make estimations of current and future busyness levels.
- <ins>Client Desktop Application</ins>: This is an app that the user will interact with to see the current and future busyness levels of the OU library. It will be GUI-based. This will include code that will scrape the OU library website to read the current study room reservations and then display the percentage of filled rooms by floor. Current busyness levels will be displayed on launch. The user will be able to select future dates to see their estimated busyness levels.

Platforms: Windows, Linux

Current Version: 0.0.0
