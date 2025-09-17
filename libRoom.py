#Package List
from bs4 import BeautifulSoup
from selenium import webdriver 
from selenium.webdriver.common.keys import Keys 
import time 
import requests

#General Varibles to contruct the webscrapper
url = "https://libcal.ou.edu/reserve/groupstudyrooms"
driver = webdriver.Firefox()
driver.get(url)
time.sleep(5)
website = driver.page_source
soup = BeautifulSoup(website, "html.parser")

#Varibles outside
#Move this into the class and put into a different functions 
timeslots = soup.find_all('a', attrs={"class":"fc-event-start"})

totalSlots = 0
openSlots = 0
closedSlots = 0
floorArry = [0, 0, 0]    

def getTotalTimeslots():
        global totalSlots
        """Return the total number of timeslots.

        Returns:
            int: The numeric number
        """
        return totalSlots
    
def getAvailable():
    global openSlots
    """Return the total number of opened timeslots.

    Returns:
        int: The numeric number
    """
    return openSlots
    
def getUnavailable():
    global closedSlots
    """Return the total number of closed timeslots.

     Returns:
        int: The numeric number
    """
    return closedSlots

def getFloordata(floor):
    global floorArry
    """Has the database call to get the number of open room for that floor. Has on the website there is only 3 floors that have group rooms. 

    Args:
        floor (int): The target floor that is either 0: LL1, 1: 3floor, 2: 4floor.

    Returns:
        boolean: Returns if the floor is busy as true or false if otherwise.
    """
    if(floorArry[floor] < 20):
        return True
    
    return False
    
#Retrieve the different floors rooms that are avaiable
def floorRetrieve(input):
    global floorArry
    text = input['title']
    if "Group Study Room LL1" in text:
        floorArry[0] = floorArry[0] + 1
    elif "Group Study Room 3" in text:
        floorArry[1] = floorArry[1] + 1
    elif "Group Study Room 4" in text:
        floorArry[2] = floorArry[2] + 1

    
#Checking if that rooms is available and returns a boolean 
#Looks through the elements title to find the word
def check_ava(input):
    #getting the text from the title attr
    text = input['title']

    #check if the substring is in the title
    if "Available" in text:
        return True

    return False

def main():
    global totalSlots, openSlots, closedSlots
    for timeslot in timeslots:
        totalSlots = totalSlots + 1
        floorRetrieve(timeslot)
        if check_ava(timeslot) == True:
            openSlots = openSlots + 1
            
        closedSlots = totalSlots - openSlots

main()

driver.close()