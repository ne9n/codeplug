#!/usr/bin/env python3
import csv
import os

# Read the existing DM32 channels
dm32_channels = []
with open('dm32_extracted/channels.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    dm32_channels = list(reader)

# Read FM38 data
fm38_data = []
with open('fm38.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        fm38_data.append(row)

print(f"Found {len(dm32_channels)} DM32 channels")
print(f"Found {len(fm38_data)} FM38 repeaters")

# Get the highest channel number from DM32
max_channel = max([int(ch['Number']) for ch in dm32_channels])
print(f"Highest DM32 channel number: {max_channel}")

# Add FM38 channels
fm38_channels = []
for idx, repeater in enumerate(fm38_data, start=max_channel + 1):
    # Parse the FM38 data
    repeater_output_freq = float(repeater['Output Freq'])
    repeater_input_freq = float(repeater['Input Freq'])
    call = repeater['Call']
    location = repeater['Location'].strip('"')
    uplink = repeater['Uplink Tone']
    downlink = repeater['Downlink Tone']
    
    # Create channel entry
    channel = {
        'Number': str(idx),
        'Name': call,
        'Mode': 'FM',
        'RX Frequency (MHz)': str(repeater_output_freq),
        'TX Frequency (MHz)': str(repeater_input_freq),
        'Power': 'High',
        'Timeout (s)': '0',
        'Bandwidth (kHz)': '25',
        'RX Tone': downlink if downlink else '',
        'TX Tone': uplink if uplink else '',
        'Squelch': '0',
        'Color Code': '',
        'Timeslot': '',
        'TX Contact': '',
        'RX Group List': '',
        'APRS': '',
        'DMR ID': '',
        'RX Only': 'No',
        'All Skip': 'No',
        'Zone Skip': 'No',
        'VOX': 'No',
        'Tone Burst': 'No',
        'No Beep': 'No',
        'No Eco': 'No',
        'DMO': 'No',
        'Roaming': 'No',
        'Talker Alias TS1': '0',
        'Talker Alias TS2': '0',
        'Use Location': 'No',
        'Latitude': '',
        'Longitude': '',
        'SFR': 'No',
        'SFR A': '0',
        'SFR B': '0'
    }
    fm38_channels.append(channel)

# Combine all channels
all_channels = dm32_channels + fm38_channels

print(f"Total channels: {len(all_channels)}")

# Write combined channels
with open('radiofoundry_codeplug_channels.csv', 'w', newline='', encoding='utf-8') as f:
    fieldnames = dm32_channels[0].keys()
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_channels)

print("✓ Created radiofoundry_codeplug_channels.csv")

# Now create zones - read existing zones first
zones = {}
with open('dm32_extracted/zones.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    for row in reader:
        zones[row['Name']] = row['Channels']

# Build FM38 zone channels
fm38_zone_channels = []
for idx in range(max_channel + 1, max_channel + 1 + len(fm38_data)):
    # Look up the channel name
    for ch in fm38_channels:
        if int(ch['Number']) == idx:
            fm38_zone_channels.append(ch['Name'])
            break

# Create the zones file
with open('radiofoundry_codeplug_zones.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Name', 'Channels'])
    
    # Write existing zones
    for zone_name, channels in zones.items():
        writer.writerow([zone_name, channels])
    
    # Write FM38 zone
    fm38_zone = '|'.join(fm38_zone_channels)
    writer.writerow(['FM38 - Analog Repeaters', fm38_zone])

print("✓ Created radiofoundry_codeplug_zones.csv")

# Copy other files
import shutil
shutil.copy('dm32_extracted/contacts.csv', 'radiofoundry_codeplug_contacts.csv')
shutil.copy('dm32_extracted/rx-group-lists.csv', 'radiofoundry_codeplug_rx-group-lists.csv')
shutil.copy('dm32_extracted/dtmf-contacts.csv', 'radiofoundry_codeplug_dtmf-contacts.csv')
shutil.copy('dm32_extracted/aprs.csv', 'radiofoundry_codeplug_aprs.csv')

print("✓ Copied supporting files")
print("\nAll RadioFoundry CSV files created successfully!")
