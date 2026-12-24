# RadioFoundry Code Plug Builder

A simple command-line tool that converts repeater data from CSV exports (RepeaterBook, Chicago Control Center, and FM38/AllStar) into RadioFoundry-compatible code plug files.

## Included hotspot zones

The `radiofoundry_codeplug_*.csv` files in this repository contain these manually
assembled DMR hotspot zones:

| Zone | Channels | Hotspot RX/TX | Color code | Timeslot |
| --- | ---: | --- | ---: | ---: |
| BM Midews | 49 | 438.800 MHz simplex | 1 | 2 |
| BM net | 65 | 438.800 MHz simplex | 1 | 2 |
| AmComm | 66 | 434.550 MHz simplex | 1 | 2 |

- **BM Midews** contains Wisconsin, Illinois, Michigan, and Iowa talkgroups
  from the local BrandMeister list, US TAC 310-319, worldwide TAC 901-903,
  and the state TACs. `BM Parrot` is a private call to 310997.
- **BM net** contains unique BrandMeister talkgroup IDs selected from the
  [DVNets DMR directory](https://dvnets.com/modes/dmr). Multiple nets can
  share one talkgroup and channel. Entries explicitly excluding BrandMeister
  were omitted.
- **AmComm** copies the BM Midews group-call IDs and adds identifiable DMR
  talkgroups from the [AmComm net schedule](https://amcomm.network/net_schedules),
  including 31551, 31665, 470, and 320. `AC Echo 9990` is an AmComm group
  call; the BrandMeister private parrot is not copied. The schedule did not
  specify a talkgroup for DMR for Dummies.

These are snapshots, not live subscriptions. Talkgroup IDs can identify
different groups on different networks, and some copied IDs are not listed
in the AmComm directory (including schedule entry 4338). Check current network
listings and net schedules before use. Channels are labeled by network and ID;
consult the directories for net names and times.

Use the current channels, zones, and contacts CSVs together with the existing
APRS, DTMF contacts, and RX group list CSVs when preparing the codeplug for
import. The `radiofoundry_codeplug_complete_2026-12-24.zip` archive contains
the current six CSVs; earlier archives do not include these updates. Rebuild
the archive after changing the CSVs. Set your own DMR ID and configure each
hotspot for its corresponding network, frequency, color code, and timeslot.
The hotspot channels have blank
per-channel DMR ID and RX group list fields; verify your radio's receive and
ID settings. Confirm frequencies are permitted and appropriate for your
location before transmitting.

**Important:** These zones are manual edits to the CSVs, not output of the
CLI builder. Running `build_radiofoundry.py` overwrites the channels, zones,
and contacts files and removes the hotspot additions. Back up the current
CSVs before regenerating. The JSON/CSV exports described below also do not
automatically include these manually added zones.

### ChicagoLand RF repeater talkgroups

Wisconsin and Illinois repeater zones are split into `Wisconsin Analog`,
`Wisconsin Digital`, `Illinois Analog`, and `Illinois Digital`. Analog zones
contain FM channels, while digital zones contain DMR channels, regardless of
band. The separate FM38 repeater zone remains available.

The existing ChicagoLand RF DMR channels use each repeater's statewide group
on timeslot 1: Illinois 3117, Wisconsin 3155, Michigan 3126, Florida 3112,
or Texas 3148. Timeslot 2 uses Midwest Regional 3169. These assignments follow
the [ChicagoLand talkgroup list](https://chicagoland-cc.net/?page_id=51);
they are not the hotspot network assignments above. Individual repeater
owners decide which talkgroups are enabled, so confirm availability with the
repeater owner before use. Regenerating with `build_radiofoundry.py` also
overwrites these RF channel and receive-group edits.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Convert CSV to code plug (JSON format)
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --chicagoland chicagoland.csv \
  --fm38 fm38.csv \
  --output codeplug.json
```

## Usage

### Basic Command
```bash
python radiofoundry_builder.py --repeaterbook rb.csv --chicagoland cc.csv --fm38 fm38.csv --output codeplug.json
```

### Available Options

```
--repeaterbook FILE     RepeaterBook CSV export file
--chicagoland FILE      Chicago Control Center CSV export file
--fm38 FILE             FM38 (AllStar/IRLP) CSV export file
--output FILE           Output file path (default: codeplug.json)
--format FORMAT         Output format: json, csv, qdmr (default: json)
--region REGION         Filter by region/state (e.g., Illinois)
--modes MODES           Filter by modes, comma-separated (e.g., DMR,FM)
--radio-name NAME       Radio name in codeplug (default: RadioFoundry)
--dmr-id ID             DMR ID in codeplug (default: 0)
--verbose, -v           Verbose output
```

## Examples

### Convert all three sources to JSON code plug
```bash
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --chicagoland chicagoland.csv \
  --fm38 fm38.csv \
  --output my_codeplug.json
```

### Create FM38 (AllStar/IRLP) only code plug
```bash
python radiofoundry_builder.py \
  --fm38 fm38.csv \
  --output allstar_codeplug.json
```

### Filter by region and modes
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --fm38 fm38.csv \
  --region Wisconsin \
  --modes FM \
  --output wisconsin_fm.json
```

### Export to CSV for review/editing
```bash
python radiofoundry_builder.py \
  --chicagoland cc.csv \
  --format csv \
  --output repeaters.csv
```

### Verbose output with custom settings
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --chicagoland cc.csv \
  --fm38 fm38.csv \
  --output codeplug.json \
  --radio-name "My Repeaters" \
  --dmr-id 1234567 \
  --verbose
```

## CSV Format

### RepeaterBook CSV Requirements
Expected columns:
- `name` - Repeater name/callsign
- `frequency_tx` - Radio transmit frequency in MHz (repeater input)
- `frequency_rx` - Radio receive frequency in MHz (repeater output)
- `offset` - Signed radio Tx-Rx offset in MHz (optional, calculated if missing)
- `mode` - Mode (FM, DMR, D-STAR, Fusion, NXDN, P25, M17, etc.)
- `location` - City/location name
- `state` - State/province abbreviation
- `latitude` - Decimal latitude
- `longitude` - Decimal longitude

**Example:**
```csv
name,frequency_tx,frequency_rx,offset,mode,location,state,latitude,longitude
W5XYZ Repeater,146.52,146.52,0,FM,Denver,CO,39.7392,-104.9903
N0ABC DMR,448.5625,443.5625,5,DMR,Denver,CO,39.7392,-104.9903
```

### Chicago Control Center CSV Requirements
Expected columns:
- `name` - Repeater name/callsign
- `frequency_tx` - Radio transmit frequency in MHz (repeater input)
- `frequency_rx` - Radio receive frequency in MHz (repeater output)
- `mode` - Mode (usually DMR for this source)
- `location` - City/location name
- `state` - State/province abbreviation
- `latitude` - Decimal latitude
- `longitude` - Decimal longitude
- `dmr_color_code` - DMR color code (1-16)
- `dmr_timeslot` - DMR timeslot (1 or 2)
- `dmr_talk_groups` - Comma-separated list of talk group IDs (e.g., "1,2,9,10")

**Example:**
```csv
name,frequency_tx,frequency_rx,mode,location,state,latitude,longitude,dmr_color_code,dmr_timeslot,dmr_talk_groups
Chicago DMR 1,448.0625,443.0625,DMR,Chicago,IL,41.8781,-87.6298,1,1,"1,2,9,10"
Chicago DMR 2,448.1375,443.1375,DMR,Chicago,IL,41.8781,-87.6298,1,2,"1,2,9,10"
```

### FM38 (AllStar/IRLP) CSV Requirements
Expected columns:
- `Output Freq` - Repeater transmit frequency in MHz (your radio's receive frequency)
- `Input Freq` - Repeater receive frequency in MHz (your radio's transmit frequency)
- `Offset` - Frequency offset (optional, calculated if missing)
- `Uplink Tone` - CTCSS tone frequency for transmission
- `Downlink Tone` - CTCSS tone frequency for reception
- `Call` - Repeater callsign/name
- `Location` - City/location name
- `County` - County name (optional)
- `State` - State/province abbreviation
- `Modes` - Supported modes (FM, AllStar, EchoLink, etc.)
- `Digital Access` - Digital access info (optional)

**Example:**
```csv
Output Freq,Input Freq,Offset,Uplink Tone,Downlink Tone,Call,Location,County,State,Modes,Digital Access
145.110000,144.51000,-,110.9,110.9,W9CVA,Meteor,Sawyer,Wisconsin,FM AllStar,
440.300000,445.30000,+,123.0,123.0,WI9DX,Washington Island,Door,Wisconsin,FM AllStar,
```

**Note:** FM38 repeaters are automatically organized into their own group/zone in the code plug output for easy access.

## Output Formats

### JSON (Default)
Generates a structured JSON code plug with channels organized into zones. This is the recommended format for compatibility with RadioFoundry and other tools.

**Structure:**
```json
{
  "version": "1.0",
  "metadata": { ... },
  "channels": [ ... ],
  "zones": [ ... ],
  "contacts": [ ... ]
}
```

FM38 repeaters appear in a dedicated zone named "FM38 - AllStar/IRLP" for easy access.

### CSV
Exports repeater data as CSV with channel numbers, frequencies, DMR settings, and location info. Useful for review and editing before final import.

### QDMR
Generates output in qdmr-compatible format for use with qdmr-based tools.

## Features

- **Automatic Deduplication** - Merges duplicate repeaters from all sources
- **Data Enrichment** - Combines data from multiple sources (e.g., DMR info from Chicago CC + frequencies from RepeaterBook)
- **Zone Organization** - Automatically organizes channels into zones by state/frequency band, with FM38 in its own group
- **Filtering** - Filter by region/state and mode
- **Multiple Formats** - Export to JSON, CSV, or qdmr format
- **Easy Integration** - Simple CLI interface, no GUI required
- **AllStar/IRLP Support** - Dedicated support for FM38 repeaters

## How It Works

1. **Load** - Reads repeater data from CSV files (all sources)
2. **Normalize** - Converts all sources to unified format
3. **Deduplicate** - Merges duplicate repeaters, preferring records with more information
4. **Organize** - Groups channels into zones by region, frequency band, and source
5. **Export** - Generates code plug in selected format

## Deduplication Logic

When the tool finds repeaters with the same frequency and location from both sources, it:
- Keeps the repeater with more complete data (DMR settings, power info, etc.)
- Merges fields from both records
- Notes the combined sources in the output
- Keeps the longer/better name

FM38 repeaters are matched with other sources where frequency and location align, allowing for data enrichment.

## Customization

You can customize the generated code plug by:
- **Radio Name** - Use `--radio-name` to set the radio's name
- **DMR ID** - Use `--dmr-id` to set your DMR ID
- **Zone Organization** - Edit the generated JSON to rearrange channels into different zones
- **Channel Filtering** - Use `--region` and `--modes` to include only specific repeaters

## Project Structure

```
radiofoundry-builder/
├── radiofoundry_builder.py    # Main CLI entry point
├── loader.py                   # CSV loading functions (includes FM38)
├── normalizer.py              # Data normalization & deduplication
├── exporter.py                # Code plug export functions
├── models.py                  # Data models
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── DESIGN_DOCUMENT.md         # Technical specification
└── sample_*.csv              # Sample data files for testing
```

## Technical Details

For detailed technical information about the RadioFoundry format, data models, and architecture, see [DESIGN_DOCUMENT.md](DESIGN_DOCUMENT.md).

## Notes on RadioFoundry Format

This tool generates code plugs compatible with:
- **RadioFoundry Firmware** - Open-source firmware for DMR radios
- **qdmr** - Cross-platform CPS tool
- **Open-firmware format** - Standard used by multiple radio manufacturers

The generated JSON format can be:
- Imported directly into RadioFoundry's web editor
- Converted to binary codeplug format using RadioFoundry tools
- Modified and re-exported by other tools

## Troubleshooting

### "File not found" error
- Check that CSV file paths are correct and files exist
- Use absolute paths or run from the directory containing the CSV files

### "Error tokenizing data" (CSV parsing error)
- Ensure CSV files have correct format with all expected columns
- Check for special characters or quoting issues in CSV data
- Try opening the CSV in a spreadsheet app to verify format

### No repeaters loaded
- Verify CSV files contain data with correct column headers
- Check that frequency values are valid numbers (MHz)
- Ensure mode and state columns are populated

### Duplicate repeaters in output
- Verify that frequency and location match for records you expect to deduplicate
- Check that "location" field is spelled consistently across CSV files
- Note: Repeaters with slightly different frequencies are kept as separate entries

## Contributing

To extend this tool:
1. Add new CSV loader formats in `loader.py`
2. Implement additional export formats in `exporter.py`
3. Add new filtering/normalization logic in `normalizer.py`

## License

MIT License - See LICENSE file (or use standard MIT if not specified)

## Resources

- [RadioFoundry Project](https://radiofoundry.org)
- [RadioFoundry GitHub](https://github.com/RadioFoundry/RadioFoundry)
- [RepeaterBook](https://www.repeaterbook.com)
- [Chicago Control Center](https://chicagoland-cc.net)
- [AllStar Network](http://allstarlink.org/)
