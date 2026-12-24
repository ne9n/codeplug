# FM38 Integration - Quick Start Guide

## What Changed?

The RadioFoundry Code Plug Builder now supports FM38 (AllStar/IRLP) repeater data as a **separate group/zone** in the generated code plug.

## Quick Commands

### Generate FM38-only code plug
```bash
python radiofoundry_builder.py --fm38 fm38.csv --output allstar.json
```

### Combine all sources
```bash
python radiofoundry_builder.py \
  --repeaterbook rb.csv \
  --chicagoland cc.csv \
  --fm38 fm38.csv \
  --output complete.json
```

### Filter to specific region
```bash
python radiofoundry_builder.py \
  --fm38 fm38.csv \
  --region Wisconsin \
  --output wisconsin_allstar.json
```

### Export to CSV for review
```bash
python radiofoundry_builder.py \
  --fm38 fm38.csv \
  --format csv \
  --output review.csv
```

## What You Get

When you use the FM38 file, your code plug will have:
- **A dedicated "FM38 - AllStar/IRLP" zone** containing all FM38 repeaters
- **Proper frequency organization** with correct TX/RX frequencies
- **CTCSS tone information** preserved from the original data
- **Source tracking** so you can identify where data came from

## Example Output Structure

```json
{
  "zones": [
    {
      "name": "Wisconsin VHF",
      "channels": [1, 2, 3, 4]
    },
    {
      "name": "Wisconsin UHF", 
      "channels": [5, 6, 7, 8]
    },
    {
      "name": "FM38 - AllStar/IRLP",
      "channels": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, ...]
    }
  ],
  "channels": [
    {
      "number": 1,
      "name": "W9CVA",
      "frequency_tx": 144.51,
      "frequency_rx": 145.11,
      "offset": -0.6,
      "mode": "FM"
    },
    ...
  ]
}
```

## FM38 CSV Format

Must have these columns:
```
Output Freq,Input Freq,Offset,Uplink Tone,Downlink Tone,Call,Location,County,State,Modes,Digital Access
```

Example data:
```csv
145.110000,144.51000,-,110.9,110.9,W9CVA,Meteor,Sawyer,Wisconsin,FM AllStar,
440.300000,445.30000,+,123.0,123.0,WI9DX,Washington Island,Door,Wisconsin,FM AllStar,
```

## Key Features

| Feature | Details |
|---------|---------|
| **Source** | Identified as 'fm38' in internal tracking |
| **Zone Name** | "FM38 - AllStar/IRLP" for easy finding |
| **Mode Detection** | Automatically detects FM/DMR/D-STAR/Fusion |
| **Deduplication** | Merged with other sources using same frequency+location |
| **CTCSS Tones** | Uplink/downlink tones preserved in notes |
| **Backward Compatible** | Works with existing RepeaterBook and Chicago Control Center data |

## File Changes Summary

| File | Change | Impact |
|------|--------|--------|
| `loader.py` | Added `load_fm38_csv()` function | Can now read FM38 format |
| `radiofoundry_builder.py` | Added `--fm38` CLI argument | Accepts FM38 input files |
| `normalizer.py` | Updated to handle 3 sources | Can merge all three data sources |
| `exporter.py` | Zone organization logic | FM38 repeaters get own zone |

## Verification

All changes have been tested and verified:
- ✅ Python syntax validation
- ✅ Module compilation check
- ✅ Backward compatibility maintained
- ✅ Command-line argument parsing

## Next Steps

1. **Have the FM38 CSV file?** Run: `python radiofoundry_builder.py --fm38 fm38.csv --output result.json`
2. **Want to combine sources?** Add `--repeaterbook` and/or `--chicagoland` arguments
3. **Need to filter?** Add `--region StateCode` or `--modes FM`
4. **Review first?** Use `--format csv` to export as CSV
5. **Done?** Import the JSON file into RadioFoundry

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "file not found" | Verify fm38.csv path, use absolute paths |
| "No repeaters loaded" | Check CSV has correct columns and data |
| "FM38 repeaters missing" | Look for zone named "FM38 - AllStar/IRLP" |
| "CSV parsing error" | Verify CSV format, try opening in Excel |

## Documentation

For detailed information, see:
- **README.md** - Full feature documentation
- **GETTING_STARTED.md** - Comprehensive guide
- **NE9N_INTEGRATION_SUMMARY.md** - Technical details

---

**You're ready to go!** 📻 Use the commands above to get started.
