import database
from datetime import datetime, timedelta

# Unit: Data simulation
# Validation: checks if all timestamps and busyness values in database are valid data tyes and format
# Boundary case: scanned devices values must be greater than or equal to 0
# Boundary case: Timestamps must be datetime objects in 'YYYY-MM-DD HH:MM:SS' format ranging from 2024-01-01 00:00:00 to the most recent timestamp in the database
# Edge case: all floor values are 0, should pass (most recent entry is all 0)
def test_valid_database_data():
    data = database.query_all_busyness_data()

    # Check if data exists
    assert data

    for row in data:
        # Check valid timestamp per row
        assert database.validate_timestamp(row[0])

        # Check valid busyness data per row
        assert database.validate_busyness_data(row)
    

# Unit: Timestamp Validation
# Validation: Checks if given timestamps are valid or not.
# Boundary case: Database contains simulated entries from 2024-10-06 00:00:00 to the most recent timestamp entry
# Edge case: invalid format timestamps should fail
# Edge case: timestamps outside of current range of database should fail
def test_timestamp():

    # Valid timestamps
    valid_timestamp1 = '2024-10-06 00:00:00'
    valid_timestamp2 = '2024-12-01 11:00:00'

    
    # Test valid timestamps (should pass)
    assert database.validate_timestamp(valid_timestamp1)
    assert database.validate_timestamp(valid_timestamp2)

    # Invalid timestamps (Bad formating, should fail)
    invalid_timestamp1 = '2024-10-06 00:00:00:000'
    invalid_timestamp2 = '20 10 06 00:00:00:000'
    invalid_timestamp3 = ''
    invalid_timestamp4 = '2024-10-06'
    invalid_timestamp5 = '2024-13-32 00:00:00:000'
    invalid_timestamp6 = '2024-10-01 50:00:00:000'

    # Test invalid timestamps
    assert not database.validate_timestamp(invalid_timestamp1)
    assert not database.validate_timestamp(invalid_timestamp2)
    assert not database.validate_timestamp(invalid_timestamp3)
    assert not database.validate_timestamp(invalid_timestamp4)
    assert not database.validate_timestamp(invalid_timestamp5)
    assert not database.validate_timestamp(invalid_timestamp6)

    # Test invalid timestamps (Out of date-time range, should fail)
    invalid_timestamp7 = '2024-10-01 00:00:00:000'
    invalid_timestamp8 = '2024-12-25 12:00:00:000'

    # Test invalid timestamps
    assert not database.validate_timestamp(invalid_timestamp7)
    assert not database.validate_timestamp(invalid_timestamp8)


# Unit: Data base query system
# Checks data accuracy
def test_query_entry_by_timestamp():
    # Time-stamps within tracked range, should return device counts
    timestamp_str1 = '2024-10-06 00:00:00' # [9,10,8,5,5,8,5]
    timestamp_str2 = '2024-11-01 12:00:00' # [186,200,271,376,206,387,118]

    device_count1 = database.query_entry_by_timestamp(timestamp_str1)
    expected_device_count1 = [9,10,8,5,5,8,5]

    i = 0
    for value in device_count1[1:]:
        assert value == expected_device_count1[i]
        i += 1

    device_count2 = database.query_entry_by_timestamp(timestamp_str2)
    expected_device_count2 = [186,200,271,376,206,387,118]

    i = 0
    for value in device_count2[1:]:
        assert value == expected_device_count2[i]
        i += 1


# Unit: database interpreter
# Boundary Case: requested date times should be within what is included in the database. 10-6-2024 00:00:00 to the most recent entry
# Validation: Dates and times not in the data base should be rejected
#Edge Case: Dates and times not at a perfect hour must  be rounded up or down
def test_interpreter():

    # Time-stamps within tracked range, should return interpreted row data
    timestamp_dt1 = datetime(2024, 10, 6, 0, 0, 0) # [9,10,8,5,5,8,5]
    timestamp_dt2 = datetime(2024, 11, 1, 12, 0, 0) # [186,200,271,376,206,387,118]


    # Time-stamps within tracked range, but not at a perfect hour, should be rounded up or down and returns interpreted row data
    timestamp_dt3 = datetime(2024, 11, 11, 7, 35, 30) # [23,83,32,52,64,24,26]
    timestamp_dt4 = datetime(2024, 12, 4, 11, 10, 5) # [26,79,76,37,24,54,46]


    # Timestamps outside of tracked range, should return list of -1
    timestamp_dt5 = datetime(2024, 10, 5, 0, 0, 0)
    timestamp_dt6 = datetime(2024, 12, 5, 12, 30, 0)

    pop_1 = database.database_interpreter(timestamp_dt1)
    expected_pop_1 = [4,5,4,2,2,4,2] # [9,10,8,5,5,8,5]
    
    i=0
    for val in pop_1:
        assert val == expected_pop_1[i]
        i += 1

    pop_2 = database.database_interpreter(timestamp_dt2)
    expected_pop_2 = [93,100,135,188,103,193,59] # [186,200,271,376,206,387,118]
    
    i=0
    for val in pop_2:
        assert val == expected_pop_2[i]
        i += 1

    pop_3 = database.database_interpreter(timestamp_dt3)
    expected_pop_3 = [11,41,16,26,32,12,13] # [23,83,32,52,64,24,26]
    
    i=0
    for val in pop_3:
        assert val == expected_pop_3[i] 
        i += 1

    pop_4 = database.database_interpreter(timestamp_dt4)
    expected_pop_4 = [13,39,38,18,12,27,23] # [26,79,76,37,24,54,46]
    
    i=0
    for val in pop_4:
        assert val == expected_pop_4[i] 
        i += 1


    # Out of range tests
    pop_5 = database.database_interpreter(timestamp_dt5)
    
    i=0
    for val in pop_5:
        assert val == -1
        i += 1

    pop_6 = database.database_interpreter(timestamp_dt6)
    
    i=0
    for val in pop_6:
        assert val == -1
        i += 1
    
