import libRoom

#check if the webscraper runs
def test_webscraper_runs():
     scraper = libRoom.main()
     
     assert scraper
     
def  test_retrieve_timeslot():
     scraper = libRoom.getTotalTimeslots()
    
     print(scraper)
    
def  test_retrieve_floordata():
     scraper = libRoom.getFloordata(1)
    
     print(scraper)

test_retrieve_timeslot()