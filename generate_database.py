import database
import os

# CHECK WITH DEV TEAM BEFORE RUNNING. TESTS WILL NEED TO BE RE_WRRITEN IF THIS MODULE IS RUN

# Interface for generating new simulated data and pushing it to the database. Only run if absolutly necessary
print("")
print("Enter 1 to generate new simulated data")
print("NOTE: Check with dev team before running! tests may have to be re-written if you proceed.")
print("Enter 0 to cancel")
while True:
    try:
        number = int(input("Enter a number: "))
        break
    except ValueError:
        print("Please enter a 0 or 1")

if number == 1:
    print('Generating new data')
    database.generate_simulated_data('CSVFiles/simulated_data.csv', num_days=60)

print("")
print("Enter 1 to push current simulated_data.csv to database")
print("Enter 0 to cancel")
while True:
    try:
        number = int(input("Enter a number: "))
        break
    except ValueError:
        print("Please enter a 0 or 1")

if number == 1:
    # Delete old database if it exists
    if os.path.exists('bizzell_db.sqlite'):
        print('Deleting old database')
        os.remove('bizzell_db.sqlite')

# Insert new data into database
print('Inserting new data')
database.insert_simulated_data('bizzell_db.sqlite', 'CSVFiles/simulated_data.csv')

latest_data = database.query_most_recent_entry()
print(f"Latest timestamp: {latest_data[0]}")
print(f"LL2 busyness: {latest_data[1]}")
