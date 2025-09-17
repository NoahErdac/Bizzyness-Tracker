# Author: Blake Shore
# This handles the calculation of busyness levels.
# It takes in the population numbers and outputs the percentage of busyness.
# This is dependent on the Database interpreter.
# The GUI depends on this.

from datetime import datetime, timedelta
import unittest
import database

class BusynessCalc:
    
    # Holds the maximum comfortable population of each
    # floor in the library from lowest to highest as an int.
    # LL2 LL1 1 2 3 4 5
    maxPop = [100, 250, 250, 200, 200, 200, 100]
    
    # Calculates the busyness level of each floor as percentage.
    # Returns: List of numbers containing the percentage of 
    # busyness of each floor from lowest to highest.
    # popList: list of integers containing the population
    # of each floor from lowest to highest.
    @staticmethod
    def calcBusyLevels(popList):
        
        # percentages that each floor is filled to
        # 0 to 100
        busyLevels = []
        
        for i in range(len(popList)):
            percentage = popList[i]/BusynessCalc.maxPop[i] * 100
            busyLevels.append(percentage)
        
        # verify each level is between 0 and 100 (inclusive)
        # Adjusts bad levels
        for i in range(len(busyLevels)):
            if not BusynessCalc.validatePercentage(busyLevels[i]):
                print("Bad level of %f%% was calculated." % busyLevels[i])
                # correct the bad level
                if busyLevels[i] < 0:
                    busyLevels[i] = 0
                elif busyLevels[i] > 100:
                    busyLevels[i] = 100
        
        return busyLevels
    
    # percentage validation function
    # returns true if valid.
    @staticmethod
    def validatePercentage(percentage):
        
        # Check if percentage is a number that between 0 and 100 (inclusive)
        return isinstance(percentage, (float, int)) and 0 <= percentage <= 100
    
    
    # Returns: list of busylevels of each floor from lowests to highest floor at the present date and time.
    # The levels are an integer or a float depending on whether the calculation had a remainder or not.
    @staticmethod
    def getCurLevels():
        
        """
        #FOR TESTING
        #The made up population of each floor as an int.
        currPop = [40, 250, 200, 100, 175, 200, 0]
        """
        # Call database_interpreter method from database.py with current date and time.
        currPop = database.database_interpreter(datetime.now())
        # print(currPop) TESTING
        
        # Use method to calculate the busy levels
        busyLevels = BusynessCalc.calcBusyLevels(currPop)
        
        return busyLevels
    
    
    # Returns: list of predicted busylevels of each floor from lowests to highest floor at the given datetime object.
    # The levels are an integer or a float depending on whether the calculation had a remainder or not.
    # The prediction algorithm uses the average busyness for the same day of the week and time as the given date as its estimate.
    # Current busyness is factored in with estimates that are within 1 hour of the current time. 
    @staticmethod
    def getFutLevels(datetimeObj):
        
        now = datetime.now() # current date and time
        # Verify that the given date and time is in the future before preceding.
        if not datetimeObj > now:
            #if not, get recorded population data, run through calc, and return.
            population = database.database_interpreter(datetimeObj)
            
            busyLevels = BusynessCalc.calcBusyLevels(population)
            return busyLevels

        # Get the average population of each floor at the given datetime object.
        averagePopulation = BusynessCalc.calcAveragePop(datetimeObj)
        
        # Time amount difference between given datetime and now
        difference = datetimeObj - now
        # Convert the difference to total minutes
        minutesDifference = difference.total_seconds() / 60
        
        # Factor in current busyness into estimate if the estimate is for less than one hour from now.
        if 0 < minutesDifference < 60:
            """
            Create a weighted average between the current population and the average population where:
            The weight is the minutes difference between now and the time of the avg pop.
            The closer the weight is to 0, the more current pop takes precedence.
            The closer the weight is to 60, the more avg pop takes precedence.
            """
            # Normalize the weight
            weightNormalized = minutesDifference / 60
            
            currPop = database.database_interpreter(now)
            
            estimatedPopulation = []
            
            # Calculate the weighted average for each floor
            for i in range(len(currPop)):
                estimatedPop = (1 - weightNormalized) * currPop[i] + weightNormalized * averagePopulation[i]
                estimatedPopulation.append(estimatedPop)
                
        else:
            estimatedPopulation = averagePopulation
        
        # Get busyness levels of estimatedPopulation
        busyLevels = BusynessCalc.calcBusyLevels(estimatedPopulation)
        return busyLevels
      
      
    # Calculates the average busyness for the same day of the week and time as the given datetime.
    # Returns: list of average population of each floor from lowests to highest floor.
    @staticmethod
    def calcAveragePop(datetimeObj):
        # Find the first day in the past that has the same day of the week as the given date
        # to be the start of the average. This also has the same time.
        datetimePast = datetimeObj
        while (datetimePast > datetime.now()):
            datetimePast = datetimePast - timedelta(days=7)
        
        # data accumulated in loop for calculating the avg.
        totalPopulation = [0, 0, 0, 0, 0, 0, 0]
        weekCount = 0
       
        # Get the population at datetimePast
        pastPopulation = database.database_interpreter(datetimePast)
       
        # Get the past population at the same day of the week and time for every week that the datebase has data on.
        while (pastPopulation[0] != -1): # database returns -1 in array when data is unavailable.
            # add next population set to total
            totalPopulation = [a + b for a, b in zip(totalPopulation, pastPopulation)] + totalPopulation[len(pastPopulation):]
            weekCount += 1
            # get previous week's population
            datetimePast = datetimePast - timedelta(days=7)
            pastPopulation = database.database_interpreter(datetimePast)
        
        # Calculate the average population
        averagePopulation = [totalPop // weekCount for totalPop in totalPopulation]
        
        return averagePopulation
            
            
# Unit Test Class
# Tests the BusynessCalc class
class TestBusynessCalc(unittest.TestCase):

    #The next 5 tests test validatePercentage function
    # Test a valid busyness percentage
    def test_valid_percentage(self):
        self.assertTrue(BusynessCalc.validatePercentage(70))

    # Test an invalid negative busyness percentage
    def test_invalid_percentage(self):
        self.assertFalse(BusynessCalc.validatePercentage(-20))

    # Boundary case: Max percentage of 100
    def test_boundary_valid_max_percentage(self):
        self.assertTrue(BusynessCalc.validatePercentage(100))
        
    # Boundary case: Min percentage of 0
    def test_boundary_valid_min_percentage(self):
        self.assertTrue(BusynessCalc.validatePercentage(0))

    # Edge case: Percentage > 100
    def test_edge_over_percentage(self):
        self.assertFalse(BusynessCalc.validatePercentage(101))
        
    #Tests calcBusyLevels function
    def test_calcBusyLevels(self):
        ExInput = [40, 240, 147, 100, 175, 200, 0]
        ExOutput = [40, 96, 58.8, 50, 87.5, 100, 0]   
        self.assertTrue(ExOutput == BusynessCalc.calcBusyLevels(ExInput))
   


# Call getCurLevels for testing and code review demonstration
# print output (busylevels)
# Run unit tests
def main():
    print("CHECKING OUTPUT FOR getCurLevels()")
    busyLevels = BusynessCalc.getCurLevels()
    
    floorNames = ["LL2", "LL1", "1", "2", "3", "4", "5"]
    
    for i in range(len(busyLevels)):
       print("The busyness level of floor %s is at %.2f%%." % (floorNames[i], busyLevels[i]))
       
    print("\nCHECKING OUTPUT FOR getFutLevels()")
    futureDate = datetime(2024, 12, 13, 12, 30, 0)
    futBusyLevels = BusynessCalc.getFutLevels(futureDate)
    
    floorNames = ["LL2", "LL1", "1", "2", "3", "4", "5"]
    
    for i in range(len(futBusyLevels)):
       print("The estimated busyness level on %s of floor %s is at %.2f%%." % (futureDate.strftime('%Y-%m-%d %H:%M:%S'), floorNames[i], futBusyLevels[i]))
       
    
if __name__ == "__main__":
    main()
    print("\nRUNNING UNIT TESTS")
    unittest.main()