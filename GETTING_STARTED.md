# RadioFoundry Code Plug Builder - Getting Started Guide

## What This Tool Does

This tool converts repeater frequency data from multiple sources:
1. **RepeaterBook** - Global amateur radio repeater database
2. **Chicago Control Center** - Regional DMR and repeater coordination system
3. **FM38** - AllStar/IRLP repeater network

...and combines them into a single RadioFoundry-compatible code plug file that you can use with your radio.

For the already assembled hotspot CSVs, see
[Included hotspot zones](README.md#included-hotspot-zones) in the README.
Those manual zones are separate from the builder output described below;
regenerating the CSVs with `build_radiofoundry.py` overwrites them.

## Why Use This Tool?

- ✅ **Merge multiple sources** - Combine RepeaterBook, Chicago Control Center, and FM38 data
- ✅ **Automatic deduplication** - Removes duplicates, keeping the most complete information
- ✅ **Easy to use** - Simple command-line tool, no complex configuration
- ✅ **Flexible output** - Export to JSON, CSV, or qdmr formats
- ✅ **Filter data** - Include only specific regions or frequency modes
- ✅ **AllStar/IRLP Support** - Dedicated FM38 group for easy access

## Step 1: Get Your Data

You need to export CSV files from one or more sources:

### From RepeaterBook
1. Go to https://www.repeaterbook.com
2. Use RepeaterBook Plus to export repeaters you want
3. Save as CSV with these columns: `name, frequency_tx, frequency_rx, offset, mode, location, state, latitude, longitude`

### From Chicago Control Center  
1. Go to https://chicagoland-cc.net
2. Download their repeater listings (or copy data into a CSV)
3. Format as CSV with these columns: `name, frequency_tx, frequency_rx, mode, location, state, latitude, longitude, dmr_color_code, dmr_timeslot, dmr_talk_groups`

### From FM38 (AllStar/IRLP)
1. Download FM38 repeater data or export from your database
2. Format as CSV with these columns: `Output Freq, Input Freq, Offset, Uplink Tone, Downlink Tone, Call, Location, County, State, Modes, Digital Access`
3. Example: Use the included `fm38.csv` file

**Don't have these files yet?** Use the sample files included with this tool to test:
```bash
python radiofoundry_builder.py --repeaterbook sample_repeaterbook.csv --output test.json
python radiofoundry_builder.py --fm38 fm38.csv --output allstar.json
```

## Step 2: Install Requirements

```bash
pip install -r requirements.txt
```

This installs pandas and pydantic for data handling.

## Step 3: Run the Tool

### Basic usage with one source:
```bash
python radiofoundry_builder.py --fm38 fm38.csv --output codeplug.json
```

### Combined usage with multiple sources:
```bash
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --chicagoland chicagoland.csv \
  --fm38 fm38.csv \
  --output my_codeplug.json
```

**Result:** A file called `my_codeplug.json` with your combined repeater data.

## Step 4: Import into RadioFoundry

The generated JSON file can be:
1. **Imported into RadioFoundry web editor** - Upload to radiofoundry.org
2. **Edited** - Open in any text editor to customize channels/zones
3. **Converted** - Use RadioFoundry tools to convert to binary format for your radio

## Common Use Cases

### 1. Create an AllStar/IRLP repeater list
```bash
python radiofoundry_builder.py \
  --fm38 fm38.csv \
  --output allstar_repeaters.json
```

This creates a code plug with all FM38 repeaters in a dedicated "FM38 - AllStar/IRLP" group.

### 2. Create a Chicago-area code plug with everything
```bash
python radiofoundry_builder.py \
  --repeaterbook rb_chicago.csv \
  --chicagoland chicagoland.csv \
  --fm38 fm38.csv \
  --region Illinois \
  --output chicago_complete.json
```

### 3. Create a DMR-only code plug
```bash
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --chicagoland chicagoland.csv \
  --modes DMR \
  --output dmr_only.json
```

### 4. Create a code plug for your specific area
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --fm38 fm38.csv \
  --region Wisconsin \
  --output wisconsin.json
```

### 5. Export as CSV for review first
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --fm38 fm38.csv \
  --format csv \
  --output review_before_import.csv
```

## Understanding the Output

The generated JSON contains:

```json
{
  "channels": [
    {
      "number": 1,
      "name": "W5XYZ Repeater",
      "frequency_tx": 146.52,
      "frequency_rx": 146.52,
      "mode": "FM"
    },
    ...
  ],
  "zones": [
    {
      "name": "Wisconsin VHF",
      "channels": [1, 2, 3]
    },
    {
      "name": "FM38 - AllStar/IRLP",
      "channels": [4, 5, 6, 7]
    },
    ...
  ],
  "contacts": [
    {
      "id": 1,
      "name": "TG 1",
      "type": "Group"
    }
  ]
}
```

**Channels** - Individual repeaters/frequencies
**Zones** - Groupings of channels (automatically organized by state, frequency band, and source)
**Contacts** - DMR talk groups (for group calls)

### FM38 Repeaters
FM38 repeaters automatically get their own zone called "FM38 - AllStar/IRLP" so you can easily find and access AllStar and IRLP repeaters without mixing them with other sources.

## Customization

### Set Your Radio Name and DMR ID
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --fm38 fm38.csv \
  --radio-name "My Awesome Radio" \
  --dmr-id 1234567 \
  --output codeplug.json
```

### Manual Editing
1. Export to JSON
2. Open in your favorite text editor
3. Edit zones, channels, or contacts as needed
4. Save and import into RadioFoundry

## Understanding FM38 Data

FM38 repeaters typically support:
- **AllStar Linking** - Connect to the worldwide AllStar network
- **EchoLink** - Internet-linked radio communications
- **IRLP** - Internet Radio Linking Project
- **D-STAR** - Digital Smart Technologies for Amateur Radio

The tool automatically detects the mode from the FM38 data and creates appropriate zone organization.

**Example FM38 repeater in output:**
```json
{
  "number": 42,
  "name": "W9CVA",
  "frequency_tx": 144.51,
  "frequency_rx": 145.11,
  "mode": "FM",
  "location": "Meteor",
  "power": "High"
}
```

This would appear in the "FM38 - AllStar/IRLP" zone.

## Troubleshooting

### I'm getting "file not found" error
- Make sure CSV files are in the same directory as the script, OR
- Use full file paths: `python radiofoundry_builder.py --fm38 /path/to/fm38.csv`

### The CSV parser is complaining
- Open your CSV file in Excel/LibreOffice to verify it's correctly formatted
- Ensure all required columns exist
- Check that text values with commas are quoted: `"TG 1,2,3"`
- For FM38: Verify columns are exactly: `Output Freq, Input Freq, Offset, Uplink Tone, Downlink Tone, Call, Location, County, State, Modes, Digital Access`

### I want to see detailed output
Add `--verbose` flag:
```bash
python radiofoundry_builder.py --fm38 fm38.csv --verbose
```

### Channels aren't in the right zones
- Zones are auto-organized by state, frequency band (VHF/UHF), and source
- FM38 repeaters are in their own "FM38 - AllStar/IRLP" zone
- You can manually reorganize zones by editing the JSON output
- Or filter by region to get just what you need

### Where are my FM38 repeaters?
- Look for a zone called "FM38 - AllStar/IRLP"
- If you're mixing sources, FM38 repeaters will have "AllStar/IRLP" in their notes field
- Use `--format csv` to see all repeaters and their sources

## Next Steps

1. **Review the README.md** - Full documentation and options
2. **Check DESIGN_DOCUMENT.md** - Technical details about formats and architecture
3. **Try the FM38 sample** - Run with the included `fm38.csv` file
4. **Get your CSV files** - Export from RepeaterBook, Chicago Control Center, and/or FM38
5. **Generate your codeplug** - Run the tool with your data
6. **Import to RadioFoundry** - Use the web editor or tools to program your radio

## Questions?

- **About this tool** - See README.md and DESIGN_DOCUMENT.md
- **About RadioFoundry** - Visit https://radiofoundry.org
- **About RepeaterBook** - Visit https://www.repeaterbook.com
- **About Chicago Control Center** - Visit https://chicagoland-cc.net
- **About AllStar** - Visit http://allstarlink.org/
- **About EchoLink** - Visit https://www.echolink.org/

## Tips for Success

✅ Start with the sample data to understand the tool
✅ Use `--verbose` to see detailed progress  
✅ Export to CSV first to review before final JSON
✅ Filter by region to manage large repeater lists
✅ Keep original CSV files for reference
✅ Back up your codeplug after importing
✅ For FM38, verify your CTCSS tones match your radio's capabilities

---

**Happy repeating!** 📻
