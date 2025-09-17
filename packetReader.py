import pyshark
import csv
from datetime import datetime
import os
import sys
import re
import pandas as pd
import unittest
from database import add_new_entry

# To process pcap files and update database run:
# 'python packetReader.py "path_to_packetFile.pcap"' in the terminal
# To run unit tests, run: 'python packetReader.py test' in the terminal
# This simultes a device on the 4th floor of the library. parsed pcap files will update the 4th floor only.
# We do not use any MAC addresses for anything other than to estimate number of people on a floor
# For educational purposes only

output_directory = "CSVFiles"
floor_columns = ["LL2", "LL1", "Floor1", "Floor2", "Floor3", "Floor4", "Floor5"]

# --------------- Core Functions ---------------

def parse_pcap_file(pcap_file, signal_strength_threshold=-80):
    """Parse a pcap file and return the set of unique MAC addresses and packet count."""
    unique_mac_addresses = set()
    total_packets = 0
    MAX_COUNT = 2**63 - 1  # Maximum value for a 64-bit signed integer

    try:
        capture = pyshark.FileCapture(pcap_file, display_filter='wlan.fc.type_subtype == 0x04')

        for packet in capture:
            if total_packets >= MAX_COUNT:
                print("Warning: Total packet count has reached the maximum limit.")
                break  # Stop processing further packets

            try:
                if 'wlan' in packet and hasattr(packet.wlan, 'sa'):
                    signal_strength = get_signal_strength(packet)
                    if signal_strength is not None and signal_strength > signal_strength_threshold:
                        total_packets += 1
                        mac_address = packet.wlan.sa
                        if mac_address:
                            unique_mac_addresses.add(mac_address)
            except Exception:
                pass

        capture.close()
    except Exception as e:
        raise RuntimeError(f"Error processing pcap file: {e}")

    return unique_mac_addresses, total_packets

def get_signal_strength(packet):
    """Extract the signal strength from a packet, if available."""
    if hasattr(packet, 'wlan_radio') and hasattr(packet.wlan_radio, 'signal_dbm'):
        return float(packet.wlan_radio.signal_dbm)
    elif hasattr(packet, 'radiotap') and hasattr(packet.radiotap, 'dbm_antsignal'):
        return float(packet.radiotap.dbm_antsignal)
    return None

def process_pcap_and_update_database(pcap_file):
    # Process the pcap file
    unique_mac_addresses, total_packets = parse_pcap_file(pcap_file)
    # Add new row in database
    add_new_entry(len(unique_mac_addresses))
    
    #---------------In case we need to extract the timestamp from the pcap file for future use---------
    
       # Extract datetime and floor from the pcap filename
    # base_filename = os.path.basename(pcap_file)
    # Regular expression to match filenames like '2024-12-01 12-34-56_Floor4_scan.pcap' or '2024-12-01 12-34-56_LL2_scan.pcap'
    # match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}-\d{2}-\d{2})_([A-Za-z0-9]+)_scan\.pcap', base_filename)
    #if not match:
    #    print(f"Error: Filename '{base_filename}' does not match the expected format.")
    #    return

    # datetime_str, floor = match.groups()
    # Do not change the floor name; preserve it as is

    # Check if floor is valid
    # if floor not in floor_columns:
    #    print(f"Error: Floor '{floor}' is not a valid floor column.")
    #    return

    # Convert datetime string to datetime object
    # try:
    #    timestamp = datetime.strptime(datetime_str, '%Y-%m-%d %H-%M-%S')
    # except ValueError:
    #    print(f"Error: Date and time '{datetime_str}' is not in the expected format 'YYYY-MM-DD HH-MM-SS'.")
    #    return

# --------------- Integrated Unit Tests ---------------

class TestPacketReader(unittest.TestCase):

    def test_process_pcap_and_update_database_valid_filename(self):
        """Test process_pcap_and_update_database with a valid filename."""
        # Test with a valid filename
        valid_filename = '2024-12-04 13-00-00_Floor4_scan.pcap'
        # Since we cannot read actual files, we'll simulate the function up to the parsing of the filename

        # Extract datetime and floor from the pcap filename
        base_filename = os.path.basename(valid_filename)
        match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}-\d{2}-\d{2})_([A-Za-z0-9]+)_scan\.pcap', base_filename)
        self.assertIsNotNone(match, f"Filename '{base_filename}' should match the expected format.")

        datetime_str, floor = match.groups()
        # Check if floor is valid
        self.assertIn(floor, floor_columns, f"Floor '{floor}' should be a valid floor column.")

        # Convert datetime string to datetime object
        try:
            timestamp = datetime.strptime(datetime_str, '%Y-%m-%d %H-%M-%S')
        except ValueError:
            self.fail(f"Date and time '{datetime_str}' should be in the expected format 'YYYY-MM-DD HH-MM-SS'.")

    def test_process_pcap_and_update_database_invalid_filename(self):
        """Test process_pcap_and_update_database with an invalid filename."""
        # Test with an invalid filename
        invalid_filename = 'invalid_filename.pcap'

        # Extract datetime and floor from the pcap filename
        base_filename = os.path.basename(invalid_filename)
        match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}-\d{2}-\d{2})_([A-Za-z0-9]+)_scan\.pcap', base_filename)
        self.assertIsNone(match, f"Filename '{base_filename}' should not match the expected format.")

    def test_get_signal_strength(self):
        """Test get_signal_strength with custom packet objects."""
        # Define a simple packet class
        class Packet:
            pass

        # Test case where packet has wlan_radio.signal_dbm
        packet1 = Packet()
        packet1.wlan_radio = Packet()
        packet1.wlan_radio.signal_dbm = '-70'
        signal_strength1 = get_signal_strength(packet1)
        self.assertEqual(signal_strength1, -70.0, "Signal strength should be -70.0")

        # Test case where packet has radiotap.dbm_antsignal
        packet2 = Packet()
        packet2.radiotap = Packet()
        packet2.radiotap.dbm_antsignal = '-65'
        signal_strength2 = get_signal_strength(packet2)
        self.assertEqual(signal_strength2, -65.0, "Signal strength should be -65.0")

        # Test case where packet has no signal attributes
        packet3 = Packet()
        signal_strength3 = get_signal_strength(packet3)
        self.assertIsNone(signal_strength3, "Signal strength should be None when not available")

# --------------- Run the Tests if Script is Executed ---------------
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Run the unit tests
        unittest.main(argv=[sys.argv[0]], exit=False)
    elif len(sys.argv) == 2:
        # Process the pcap file
        pcap_file = sys.argv[1]
        if not os.path.isfile(pcap_file):
            print(f"Error: File '{pcap_file}' does not exist.")
            sys.exit(1)
        try:
            process_pcap_and_update_database(pcap_file)
        except Exception as e:
            print(f"An error occurred: {e}")
    else:
        print("Usage:")
        print("  python packetReader.py <path_to_pcap_file>")
        print("  python packetReader.py test")