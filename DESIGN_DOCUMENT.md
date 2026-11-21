# RadioFoundry Code Plug Builder - Design Document

## Executive Summary

A simple command-line tool that loads repeater data from CSV files (RepeaterBook and Chicago Control Center), normalizes it, and generates a RadioFoundry-compatible code plug file.

## 1. Project Overview

### 1.1 Objectives
- Load repeater data from CSV files (RepeaterBook export)
- Load DMR repeater/talk group data from CSV file (Chicago Control Center)
- Normalize both sources into unified format
- Generate RadioFoundry code plug file
- Simple CLI interface

### 1.2 Scope
- **Included**: CSV parsing, data normalization, code plug generation, CLI
- **Out of Scope**: Web scraping, GUI, database, scheduling

---

## 2. Data Sources

### 2.1 RepeaterBook CSV
- Format: CSV export from RepeaterBook Plus
- Columns: repeater name, frequency_tx, frequency_rx, offset, mode, location, state, lat, lon
- Input: `repeaterbook.csv`

### 2.2 Chicago Control Center CSV
- Format: CSV export from ChicagoLand site
- Columns: repeater name, frequency_tx, frequency_rx, mode, location, state, lat, lon, dmr_color_code, dmr_timeslot, dmr_talk_groups
- Input: `chicagoland.csv`

---

## 3. Architecture

Simple linear pipeline:

```
repeaterbook.csv → Load & Parse → Normalize → Deduplicate → Export RadioFoundry
      +
chicagoland.csv →→→→→→→→→→→→→→→→↓
```

## 4. Command-Line Interface

```bash
# Basic usage
python radiofoundry_builder.py --repeaterbook repeaterbook.csv --chicagoland chicagoland.csv --output codeplug.rdt

# Options
--repeaterbook FILE     RepeaterBook CSV file
--chicagoland FILE      Chicago Control Center CSV file
--output FILE           Output file path (default: codeplug.rdt)
--format FORMAT         Output format: rdt, json, csv (default: rdt)
--region REGION         Filter by region (e.g., Illinois, Chicago)
--modes FM,DMR          Filter by modes (comma-separated)
--verbose               Verbose output
```

## 5. Project Structure

```
radiofoundry-builder/
├── README.md
├── requirements.txt
├── main.py
├── loader.py              # CSV loading
├── models.py              # Data models
├── normalizer.py          # Data normalization
├── exporter.py            # RadioFoundry export
└── utils.py
```

## 6. Data Model

```python
@dataclass
class Repeater:
    name: str
    frequency_tx: float          # Radio transmit MHz (repeater input)
    frequency_rx: float          # Radio receive MHz (repeater output)
    offset: float                # MHz
    mode: str                    # FM, DMR, etc.
    location: str
    state: str
    latitude: float
    longitude: float
    source: str                  # 'repeaterbook' or 'chicagoland'
    dmr_color_code: int = None
    dmr_timeslot: int = None
    dmr_talk_groups: List[int] = None
```

## 7. Implementation Steps

1. **CSV Loader**
   - Load RepeaterBook CSV
   - Load Chicago Control Center CSV
   - Handle missing columns gracefully

2. **Data Normalization**
   - Convert both CSV sources to unified Repeater objects
   - Handle different column names/formats

3. **Deduplication**
   - Merge records with same frequency + location
   - Merge records from different sources for same repeater

4. **RadioFoundry Export**
   - Research RadioFoundry file format (.rdt, .xml, .json?)
   - Map Repeater objects to RadioFoundry schema
   - Generate output file

5. **CLI Wrapper**
   - Argument parsing (argparse)
   - Main execution flow
   - Error handling & logging

## 8. Dependencies

```
pandas>=1.5.0           # CSV loading & manipulation
pydantic>=1.10.0        # Data validation
```

That's it! No web scraping needed.

## 9. RadioFoundry Codeplug Format Research

Based on RadioFoundry GitHub documentation:

### Format Overview
RadioFoundry supports two codeplug formats:
1. **Open-Firmware Format** - Traditional format used by qdmr and other tools (56-byte channel records, BCD encoding)
2. **Native Format** (draft) - Planned new format with better structure

### Current Working Format (Open-Firmware/qdmr compatible)
RadioFoundry currently stores codeplug data compatible with qdmr and uses the open-firmware CPS format.

**Key Components:**
- **Channels (1-1024)** - 56-byte records per channel
  - Name (16 bytes, ASCII, 0xFF padded)
  - RX/TX frequencies (10 Hz BCD format)
  - Offset (10 Hz BCD)
  - Mode (FM, DMR, D-STAR, Fusion, etc.)
  - CTCSS/DCS tones
  - Color code (DMR)
  - Timeslot (DMR, 1 or 2)
  - Contact index / Talk group
  - Power level
  - Various flags

- **Zones (0-67)** - Up to 80 channels per zone
  - Zone name
  - Channel list

- **Contacts (1-1024)** - Talk targets
  - Name
  - ID number
  - Type (Group, Individual, All)

- **RX Group Lists (1-76)** - Listening lists for group calls
  - Name  
  - List of contact indices

- **General Settings**
  - Radio name
  - DMR ID
  - Hang times

### Export Formats Supported
RadioFoundry's web editor and tools export to:
- **DfuSe binary format** - dmrconf's binary codeplug format
- **qdmr format** - Compatible with qdmr CPS
- **CSV** - For data interchange

### Implementation Strategy
To build RadioFoundry code plugs from CSV:
1. Parse CSV columns mapping to channel fields
2. Build channel records in open-firmware format
3. Organize channels into zones
4. Create contacts from DMR talk group IDs
5. Create RX group lists
6. Export in qdmr or DfuSe binary format

