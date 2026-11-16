# RadioFoundry Code Plug Builder - Getting Started Guide

## What This Tool Does

This tool converts repeater frequency data from two sources:
1. **RepeaterBook** - Global amateur radio repeater database
2. **Chicago Control Center** - Regional DMR and repeater coordination system

...and combines them into a single RadioFoundry-compatible code plug file that you can use with your radio.

## Why Use This Tool?

- ✅ **Merge multiple sources** - Combine RepeaterBook and Chicago Control Center data
- ✅ **Automatic deduplication** - Removes duplicates, keeping the most complete information
- ✅ **Easy to use** - Simple command-line tool, no complex configuration
- ✅ **Flexible output** - Export to JSON, CSV, or qdmr formats
- ✅ **Filter data** - Include only specific regions or frequency modes

## Step 1: Get Your Data

You need to export CSV files from both sources:

### From RepeaterBook
1. Go to https://www.repeaterbook.com
2. Use RepeaterBook Plus to export repeaters you want
3. Save as CSV with these columns: `name, frequency_tx, frequency_rx, offset, mode, location, state, latitude, longitude`

### From Chicago Control Center  
1. Go to https://chicagoland-cc.net
2. Download their repeater listings (or copy data into a CSV)
3. Format as CSV with these columns: `name, frequency_tx, frequency_rx, mode, location, state, latitude, longitude, dmr_color_code, dmr_timeslot, dmr_talk_groups`

**Don't have these files yet?** Use the sample files included with this tool to test:
```bash
python radiofoundry_builder.py --repeaterbook sample_repeaterbook.csv --output test.json
```

## Step 2: Install Requirements

```bash
pip install -r requirements.txt
```

This installs pandas and pydantic for data handling.

## Step 3: Run the Tool

Basic usage:
```bash
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --chicagoland chicagoland.csv \
  --output my_codeplug.json
```

**Result:** A file called `my_codeplug.json` with your combined repeater data.

## Step 4: Import into RadioFoundry

The generated JSON file can be:
1. **Imported into RadioFoundry web editor** - Upload to radiofoundry.org
2. **Edited** - Open in any text editor to customize channels/zones
3. **Converted** - Use RadioFoundry tools to convert to binary format for your radio

## Common Use Cases

### 1. Create a Chicago-area code plug
```bash
python radiofoundry_builder.py \
  --chicagoland chicagoland.csv \
  --region Illinois \
  --output chicago_codeplug.json
```

### 2. Create a DMR-only code plug
```bash
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --chicagoland chicagoland.csv \
  --modes DMR \
  --output dmr_only.json
```

### 3. Create a code plug for my specific area
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --region Colorado \
  --output colorado.json
```

### 4. Export as CSV for review first
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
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
      "name": "Colorado VHF",
      "channels": [1, 2, 3]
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
**Zones** - Groupings of channels (automatically organized by state and frequency band)
**Contacts** - DMR talk groups (for group calls)

## Customization

### Set Your Radio Name and DMR ID
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --radio-name "My Awesome Radio" \
  --dmr-id 1234567 \
  --output codeplug.json
```

### Manual Editing
1. Export to JSON
2. Open in your favorite text editor
3. Edit zones, channels, or contacts as needed
4. Save and import into RadioFoundry

## Troubleshooting

### I'm getting "file not found" error
- Make sure CSV files are in the same directory as the script, OR
- Use full file paths: `python radiofoundry_builder.py --repeaterbook /path/to/rb.csv`

### The CSV parser is complaining
- Open your CSV file in Excel/LibreOffice to verify it's correctly formatted
- Ensure all required columns exist (see DESIGN_DOCUMENT.md for column names)
- Check that text values with commas are quoted: `"TG 1,2,3"`

### I want to see detailed output
Add `--verbose` flag:
```bash
python radiofoundry_builder.py --repeaterbook rb.csv --verbose
```

### Channels aren't in the right zones
- Zones are auto-organized by state and frequency band (VHF/UHF)
- You can manually reorganize zones by editing the JSON output
- Or filter by region to get just what you need

## Next Steps

1. **Review the README.md** - Full documentation and options
2. **Check DESIGN_DOCUMENT.md** - Technical details about formats and architecture
3. **Try the samples** - Run with sample_*.csv files to see how it works
4. **Get your CSV files** - Export from RepeaterBook and Chicago Control Center
5. **Generate your codeplug** - Run the tool with your data
6. **Import to RadioFoundry** - Use the web editor or tools to program your radio

## Questions?

- **About this tool** - See README.md and DESIGN_DOCUMENT.md
- **About RadioFoundry** - Visit https://radiofoundry.org
- **About RepeaterBook** - Visit https://www.repeaterbook.com
- **About Chicago Control Center** - Visit https://chicagoland-cc.net

## Tips for Success

✅ Start with the sample data to understand the tool
✅ Use `--verbose` to see detailed progress  
✅ Export to CSV first to review before final JSON
✅ Filter by region to manage large repeater lists
✅ Keep original CSV files for reference
✅ Back up your codeplug after importing

---

**Happy repeating!** 📻
