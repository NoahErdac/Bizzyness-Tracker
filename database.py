import sqlite3
import csv
from datetime import datetime, timedelta
import random
import re
import os
import logging

# Logging configuration
logging.basicConfig(
    filename='database_queries.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Query all data in database
def query_all_busyness_data():
    """
    Retrieves all busyness data for all floors from the database.

    Returns:
    tuple: list of tuples, each tuple representing a row in the table
        Each tuple contains: (timestamp, LL2, LL1, Floor1, Floor2, Floor3, Floor4, Floor5)
        where timestamp is a string in 'YYYY-MM-DD HH:MM:SS' format,
        and floor values are integers representing device counts.

    Example usage:
    >>> all_data = query_all_busyness_data()
    >>> print(all_data)
    """
    logging.info("Executing query_all_busyness_data()")
    connection = sqlite3.connect('bizzell_db.sqlite')
    cursor = connection.cursor()
    
    query = "SELECT * FROM busyness_matrix ORDER BY timestamp"
    logging.info(f"Executing SQL query: {query}")
    
    cursor.execute(query)
    data = cursor.fetchall()
    
    connection.close()
    logging.info(f"Query returned {len(data)} rows")
    
    return data

# Querys most recent entry in database.
def query_most_recent_entry():
    """
    Retrieves the most recent busyness data entry for all floors from the database.

    Returns:
    tuple: A tuple containing (timestamp, LL2, LL1, Floor1, Floor2, Floor3, Floor4, Floor5)
           where timestamp is a string in 'YYYY-MM-DD HH:MM:SS' format,
           and floor values are integers representing device counts.

    Example usage:
    >>> latest_data = query_most_recent_entry()
    >>> print(f"Latest timestamp: {latest_data[0]}")
    >>> print(f"LL2 busyness: {latest_data[1]}")
    """
    connection = sqlite3.connect('bizzell_db.sqlite')
    cursor = connection.cursor()
    
    query = "SELECT * FROM busyness_matrix ORDER BY timestamp DESC LIMIT 1"
    
    cursor.execute(query)
    data = cursor.fetchone()
    
    connection.close()
    
    return data


# Query specific entry.
def query_entry_by_timestamp(timestamp_str):
    """
    Retrieves busyness for a given timestamp.

    Parameters:
        timestamp_str: timestamp_str is a string in 'YYYY-MM-DD HH:MM:SS' format

    Returns:
    tuple: A tuple containing (timestamp, LL2, LL1, Floor1, Floor2, Floor3, Floor4, Floor5)
           where timestamp is a string in 'YYYY-MM-DD HH:MM:SS' format,
           and floor values are integers representing device counts.

    Example usage:
    >>> timestamp1 ='2024-10-06 00:00:00'
    >>> data = query_entry_by_timestamp(timestamp)
    >>> print(data)
    """
    try:
        # Check if given timestamp is valid
        if not validate_timestamp(timestamp_str):
            return None

        connection = sqlite3.connect('bizzell_db.sqlite')
        cursor = connection.cursor()

        query = "SELECT * FROM busyness_matrix WHERE timestamp = ?"

        cursor.execute(query, (timestamp_str,))
    
        data = cursor.fetchone()

        connection.close()

        # Check if data in given row is valid
        if not validate_busyness_data(data):
            print("Invalid Data")
            return None

        return data
    
    # Catch SQL lite error
    except sqlite3.Error as e:
        logging.error(f"Database error occurred: {e}")
        return None
    
    # Catch any error
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        return None


# Validate timestamp function
def validate_timestamp(timestamp_str):

    logging.info(f"Validating timestamp: {timestamp_str}")

    # Check if the timestamp matches the expected format
    pattern = r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$'
    if not re.match(pattern, timestamp_str):
        logging.warning(f"Invalid timestamp format: {timestamp_str}")
        return False
    
    # Try to parse the timestamp
    try:
        timestamp_dt = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
    except ValueError:
        logging.warning(f"Timestamp parsing error occurred: {timestamp_str}")
        return False
    
    start_date = datetime(2024, 10, 6, 0, 0, 0)  # 10/6/2024  12:00:00 AM
    most_recent_data = query_most_recent_entry()
    end_date = datetime.strptime(most_recent_data[0], '%Y-%m-%d %H:%M:%S') # most recent date time

    # Check if timestamp is in the range
    if not start_date <= timestamp_dt <= end_date:
        logging.warning(f"Given timestamp is outside available range: {timestamp_str}")
        return False
    
    return True

# Validate busyness data
def validate_busyness_data(row):
    for value in row[1:]:
        if not isinstance(value, int) and value >= 0:
            return False
        
    return True

# Generate row. Helper function for generate simultaed data
def generate_row(timestamp_str, hour):
    row_data = [timestamp_str]

    # Morning generations
    if 8 <= hour <= 11:
        row_data.append(random.randint(20, 50)) #LL2
        row_data.append(random.randint(20, 120)) #LL1
        row_data.append(random.randint(20, 120)) #Floor1
        row_data.append(random.randint(20, 100)) #Floor2
        row_data.append(random.randint(20, 80)) #Floor3
        row_data.append(random.randint(20, 60)) #Floor4
        row_data.append(random.randint(10, 50))  #Floor5
    # Peak generations
    elif 12 <= hour <= 15:
        row_data.append(random.randint(60, 200)) #LL2
        row_data.append(random.randint(200, 500)) #LL1
        row_data.append(random.randint(140, 500)) #Floor1
        row_data.append(random.randint(100, 400)) #Floor2
        row_data.append(random.randint(100, 400)) #Floor3
        row_data.append(random.randint(100, 400)) #Floor4
        row_data.append(random.randint(60, 200))  #Floor5
    # Evening generations
    elif 16 <= hour <= 22:
        row_data.append(random.randint(40, 100)) #LL2
        row_data.append(random.randint(60, 120)) #LL1
        row_data.append(random.randint(60, 120)) #Floor1
        row_data.append(random.randint(40, 60)) #Floor2
        row_data.append(random.randint(20, 40)) #Floor3
        row_data.append(random.randint(20, 40)) #Floor4
        row_data.append(random.randint(10, 20))  #Floor5
    # Overnight generations
    else:
        row_data.append(random.randint(5, 10)) #LL2
        row_data.append(random.randint(5, 15)) #LL1
        row_data.append(random.randint(5, 15)) #Floor1
        row_data.append(random.randint(5, 10)) #Floor2
        row_data.append(random.randint(5, 10)) #Floor3
        row_data.append(random.randint(5, 10)) #Floor4
        row_data.append(random.randint(5, 10))  #Floor5

    return row_data

# Function for the packet reader updating the database
def add_new_entry(new_data):
    """
    Adds a new busyness entry to the database. For demo purposes, only the 4th floor contains data
    from the packet reader. The rest of the floors have simulated data.
    
    Parameters:
        new_data: Integer that represents the scanned devices from the packet reader. Gets assigned to the 4th floor
    
    Returns:
        bool: True if insertion successful, False otherwise
    """

    # Get previous entry
    prev_data = query_most_recent_entry()

    # Get timestamp from previous entry
    prev_timestamp_str = prev_data[0]

    # Turn timestamp string into date time object
    prev_timestamp_dt = datetime.strptime(prev_timestamp_str, '%Y-%m-%d %H:%M:%S')

    # Get the current date time for the current new entry. Adds one hour
    curr_timestamp_dt = prev_timestamp_dt + timedelta(hours=1) 

    # Get the hour for the new entry
    hour = curr_timestamp_dt.hour

    # Turn current timestamp date time object into string
    curr_timestamp_str = curr_timestamp_dt.strftime('%Y-%m-%d %H:%M:%S')

    # Logging statement
    logging.info(f"Adding new entry at timestamp {curr_timestamp_str}")

    # Generate row with simulated data
    new_row = generate_row(curr_timestamp_str, hour)

    # Replace the 4th floor data with data from packet reader
    new_row[6] = new_data

    # Debug print statement
    print(new_row)

    try:
        # Open database
        connection = sqlite3.connect('bizzell_db.sqlite')
        cursor = connection.cursor()

        # Insert new row
        cursor.execute('''
            INSERT INTO busyness_matrix (timestamp, LL2, LL1, Floor1, Floor2, Floor3, Floor4, Floor5)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', new_row)
    
        connection.commit()
        connection.close()
        
        return True
    
    except sqlite3.Error as e:
        logging.error(f"Database error occurred when adding data to {curr_timestamp_str}: {e}")
        connection.close()

        return False
    
    # Catch any error
    except Exception as e:
        logging.error(f"Unexpected error when adding data to {curr_timestamp_str}: {e}")
        connection.close()

        return False

# Generate simulated data for the data base, should not need to use unless we want to change the data in current dabase
def generate_simulated_data(filename, num_days=30):
    floors = ['LL2', 'LL1', 'Floor1', 'Floor2', 'Floor3', 'Floor4', 'Floor5']
    
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['timestamp'] + floors)  # Header row

        # Start date and time is 10-6-2024 at 12am
        start_date = datetime(2024, 10, 6, 0, 0, 0)
        
        # Loop through specfied amount of days
        for day in range(num_days - 1):
            current_date = start_date + timedelta(days=day)
            
            # Loop through hours
            for hour in range(24):
                timestamp_dt = current_date + timedelta(hours=hour)
                timestamp_str = timestamp_dt.strftime('%Y-%m-%d %H:%M:%S')
                
                row_data = generate_row(timestamp_str, hour)
                    
                # Write row data to current row
                writer.writerow(row_data)

        # Stop at 12pm on last day
        day = 59
        hour = 0

        current_date = start_date + timedelta(days=day)

        # Loop through hours
        for hour in range(13):
            timestamp_dt = current_date + timedelta(hours=hour)
            timestamp_str = timestamp_dt.strftime('%Y-%m-%d %H:%M:%S')
                
            row_data = generate_row(timestamp_str, hour)
                    
            # Write row data to current row
            writer.writerow(row_data)


# Insert simulated data into database. should not need to use unless we want to change the data in current dabase
def insert_simulated_data(db_filename, filename):

    connection = sqlite3.connect(db_filename)
    cursor = connection.cursor()

    # Create the table if it doesn't exist
    cursor.execute('''
        CREATE TABLE busyness_matrix(
        timestamp DATETIME PRIMARY KEY,
        LL2 INTEGER,
        LL1 INTEGER,
        Floor1 INTEGER,
        Floor2 INTEGER,
        Floor3 INTEGER,
        Floor4 INTEGER,
        Floor5 INTEGER
    )
    ''')
    
    with open(filename) as simulated_data:
        simulated_data_csv = csv.reader(simulated_data)
        next(simulated_data_csv)
        for row in simulated_data_csv:

            cursor.execute('''
                INSERT INTO busyness_matrix (timestamp, LL2, LL1, Floor1, Floor2, Floor3, Floor4, Floor5)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', row) 

    connection.commit()
    connection.close()

# Database Interpreter
def database_interpreter(timestamp_datetime):
    """
    Estimates population on floor based on the number of devices scanned.

    Parameters:
        timestamp_datetime: timestamp_datetime is a datetime object in 'YYYY-MM-DD HH:MM:SS' format

    Returns:
    list:  A list containing (LL2_pop, LL1_pop, Floor1_pop, Floor2_pop, Floor3_pop, Floor4_pop, Floor5_pop)
           where each element is a integer value representing the estimated population of each floor

           If given timestamp is in valid or outside the range available in the database, a list of all -1's is returned

    Example usage:
    >>> timestamp_datetime = datetime(2024, 3, 15, 14, 30, 0)  # Year, Month, Day, Hour, Minute, Second
    >>> pop_list = database_interpreter(timestamp_datetime)
    >>> print(pop_list)
    """

    # Round given timestamp to nearest hour
    rounded_dt = round_to_nearest_hour(timestamp_datetime)

    # Turn rounded timestamp into a string  
    rounded_str = rounded_dt.strftime('%Y-%m-%d %H:%M:%S')

    # If timestamp is not valid, return list of -1s
    if not validate_timestamp(rounded_str):
        return [-1,-1,-1,-1,-1,-1,-1]

    # If timestamp is valid, proceed with querying the database
    pop_list = []

    row = query_entry_by_timestamp(rounded_str)

    # Divide number of devices in 2. Every person is expected to have a phone and laptop
    for value in row[1:]:
        pop_list.append(int(value/2))

    return pop_list

# Helper function for database interpreter.
def round_to_nearest_hour(dt):
    '''
    Rounds any date time object to the nearest hour. 

    Parameters: dt: date time object

    Returns:
    datetime: date time object of the original data and time rounded to the nearest hour.

    Example usage:
    >>> now = datetime.now()
    >>> rounded = round_to_nearest_hour(now)

    >>> print("Original:", now)
    >>> print("Rounded:", rounded)

    >>> roundedStr = rounded.strftime('%Y-%m-%d %H:%M:%S')
    '''
    # If the minutes and seconds are 30 or more, round up
    if dt.minute >= 30 or (dt.minute == 29 and dt.second >= 30):
        return (dt.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1))
    # Otherwise, round down
    else:
        return dt.replace(minute=0, second=0, microsecond=0)


# Generates new simulated data, updates the database, and prints the most recent entry for logging purposes
def update_database():
    # Generate new simulated data
    print('Generating new data')
    generate_simulated_data('CSVFiles/simulated_data.csv', num_days=59)

    # Delete old database if it exists
    if os.path.exists('bizzell_db.sqlite'):
        print('Deleting old database')
        os.remove('bizzell_db.sqlite')

    # Insert new data into database
    print('Inserting new data')
    insert_simulated_data('bizzell_db.sqlite', 'CSVFiles/simulated_data.csv')

    latest_data = query_most_recent_entry()
    print(f"Latest timestamp: {latest_data[0]}")
    print(f"LL2 busyness: {latest_data[1]}")