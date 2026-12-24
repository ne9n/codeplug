# FM38 Integration Summary

## Overview
The FM38 (AllStar/IRLP repeater network) support has been successfully integrated into the RadioFoundry Code Plug Builder. FM38 repeaters are now automatically loaded, organized, and grouped as a separate zone in generated code plugs.

## Changes Made

### 1. **loader.py** - Added FM38 CSV Loader
- **New Function:** `load_fm38_csv(filepath: str) -> List[Repeater]`
  - Parses FM38 CSV format with columns: Output Freq, Input Freq, Offset, Uplink Tone, Downlink Tone, Call, Location, County, State, Modes, Digital Access
  - Automatically detects mode (FM, DMR, D-STAR, Fusion)
  - Sets source to 'fm38' for proper grouping
  - Includes AllStar/IRLP information in notes field

- **Updated Function:** `load_csv_files()`
  - Now accepts optional `fm38_path` parameter
  - Returns tuple of (rb_repeaters, cc_repeaters, fm38_repeaters)
  - Maintains backward compatibility with existing code

### 2. **radiofoundry_builder.py** - CLI Integration
- Added `--fm38` command-line argument for FM38 CSV input
- Updated validation logic to accept FM38 as a valid source
- Updated file loading and status reporting to include FM38 repeater counts
- Updated normalizer call to pass fm38_repeaters

### 3. **normalizer.py** - Data Merge Support
- Updated `normalize_all_data()` function signature
  - Now accepts optional `fm38_repeaters` parameter
  - Combines all three sources (RepeaterBook, Chicago Control Center, FM38)
  - Maintains backward compatibility

### 4. **exporter.py** - Zone Organization
- Updated `_organize_zones()` method in RadioFoundryExporter
  - FM38 repeaters now get their own dedicated zone: "FM38 - AllStar/IRLP"
  - Other repeaters still organized by state and frequency band
  - Makes FM38 repeaters easy to find and manage

## Features

### Dedicated FM38 Zone
FM38 repeaters automatically appear in a separate zone called "FM38 - AllStar/IRLP" in the generated code plug, making them easy to access without mixing with other repeater sources.

### Mode Detection
The loader automatically detects supported modes from the "Modes" column:
- **FM** (default) - Standard FM analog
- **DMR** - Digital Mobile Radio
- **D-STAR** - Digital Smart Technologies for Amateur Radio
- **FUSION** - Yaesu System Fusion

### CTCSS Tone Support
FM38 loader preserves CTCSS tone information:
- Uplink Tone (transmit)
- Downlink Tone (receive)
- Stored in the repeater notes field

### Deduplication
FM38 repeaters are automatically deduplicated with other sources using the same logic:
- Matched by frequency and location
- Merged data enriches information from all sources
- Keeps most complete data

## Usage Examples

### FM38 Only
```bash
python radiofoundry_builder.py \
  --fm38 fm38.csv \
  --output allstar_codeplug.json
```

### FM38 + RepeaterBook
```bash
python radiofoundry_builder.py \
  --repeaterbook repeaterbook.csv \
  --fm38 fm38.csv \
  --output combined_codeplug.json
```

### FM38 + Chicago Control Center + RepeaterBook
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --chicagoland cc.csv \
  --fm38 fm38.csv \
  --output full_codeplug.json
```

### FM38 with Filtering
```bash
python radiofoundry_builder.py \
  --fm38 fm38.csv \
  --region Wisconsin \
  --output wisconsin_allstar.json
```

## CSV Format Reference

### FM38 CSV Columns
| Column | Required | Description | Example |
|--------|----------|-------------|---------|
| Output Freq | Yes | Repeater transmit frequency (radio RX) | 145.110000 |
| Input Freq | Yes | Repeater receive frequency (radio TX) | 144.51000 |
| Offset | No | Frequency offset direction/amount | - or + |
| Uplink Tone | Yes | CTCSS tone for transmission | 110.9 |
| Downlink Tone | Yes | CTCSS tone for reception | 110.9 |
| Call | Yes | Repeater callsign/name | W9CVA |
| Location | Yes | City/location name | Meteor |
| County | No | County name | Sawyer |
| State | Yes | State abbreviation | Wisconsin |
| Modes | Yes | Supported modes | FM AllStar |
| Digital Access | No | Digital network access info | (empty or EchoLink, IRLP, etc.) |

**Example:**
```csv
Output Freq,Input Freq,Offset,Uplink Tone,Downlink Tone,Call,"Location",County,State,Modes,Digital Access
145.110000,144.51000,-,110.9,110.9,W9CVA,"Meteor",Sawyer,Wisconsin,FM AllStar ,
440.300000,445.30000,+,123.0,123.0,WI9DX,"Washington Island",Door,Wisconsin,FM AllStar ,
```

## Implementation Notes

### File Compatibility
- All Python files maintain syntactic compatibility with Python 3.6+
- Backward compatible with existing code and scripts
- No breaking changes to existing APIs

### Error Handling
- Invalid rows in FM38 CSV are skipped with a warning message
- Partial data is preserved when columns are missing
- Defaults to FM mode if mode detection fails

### Zone Organization Logic
```
If repeater.source == 'fm38':
    zone_name = "FM38 - AllStar/IRLP"
Else:
    zone_name = "{State} {Band}"  # Where Band is VHF/220/UHF
```

## Testing

All Python files have been validated for:
- ✓ Syntax correctness
- ✓ Module compilation
- ✓ Import compatibility

## Next Steps

1. **Installation:** Install required dependencies: `pip install -r requirements.txt`
2. **Testing:** Run with the included fm38.csv file
3. **Integration:** Combine FM38 with other data sources as needed
4. **Import:** Use generated code plug with RadioFoundry or other tools

## Documentation Updates

The following files have been updated with FM38 information:
- **README.md** - Added FM38 format specifications, examples, and features
- **GETTING_STARTED.md** - Added FM38 quick start guide and troubleshooting

## Related Files

- [loader.py](loader.py) - FM38 loader implementation
- [radiofoundry_builder.py](radiofoundry_builder.py) - CLI interface
- [normalizer.py](normalizer.py) - Data merging logic
- [exporter.py](exporter.py) - Zone organization
- [fm38.csv](fm38.csv) - Sample FM38 data
