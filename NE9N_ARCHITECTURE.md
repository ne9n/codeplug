# FM38 Integration Architecture

## Data Flow Diagram

```
INPUT SOURCES
==============

RepeaterBook CSV          Chicago Control Center CSV        FM38 CSV
     (Optional)                   (Optional)                (Optional)
        |                              |                         |
        v                              v                         v
   
   loader.py               loader.py                      loader.py
   load_repeaterbook_csv() load_chicagoland_csv()        load_fm38_csv()
        |                              |                         |
        v                              v                         v
   
   List[Repeater]        List[Repeater]                 List[Repeater]
   source='repeaterbook' source='chicagoland'           source='fm38'
        |                              |                         |
        +---------- MERGE ALL THREE SOURCES ----------+
                              |
                              v
                      normalizer.py
                   normalize_all_data()
                              |
        +--------- DEDUPLICATE & FILTER --------+
        |
        v
   List[Repeater]
   (Merged & Sorted)
        |
        v
    exporter.py
  RadioFoundryExporter
        |
        +--- _organize_zones() ---+
        |                          |
        | For each repeater:       |
        |   if source == 'fm38':   |
        |     zone = "FM38 - AllStar/IRLP"
        |   else:
        |     zone = "{State} {Band}"
        |
        v
   
JSON / CSV / QDMR Output
   - Channels grouped by zone
   - FM38 in dedicated "FM38 - AllStar/IRLP" zone
   - Other repeaters by state+band
```

## Class/Function Hierarchy

```
radiofoundry_builder.py (Main Entry Point)
├── load_csv_files() [from loader.py]
│   ├── load_repeaterbook_csv() → List[Repeater]
│   ├── load_chicagoland_csv() → List[Repeater]
│   └── load_fm38_csv() → List[Repeater]  ← NEW
│
├── normalize_all_data() [from normalizer.py]
│   ├── deduplicate_repeaters()
│   ├── filter_by_region()
│   └── filter_by_modes()
│
└── export_codeplug() [from exporter.py]
    └── RadioFoundryExporter
        ├── _organize_zones()
        │   └── FM38 → "FM38 - AllStar/IRLP" zone
        ├── to_json()
        ├── to_csv()
        └── to_qdmr()
```

## FM38-Specific Processing

```
FM38 CSV Input
└─ load_fm38_csv()
   ├─ Parse columns:
   │  ├─ Output Freq → frequency_rx (radio receives repeater output)
   │  ├─ Input Freq → frequency_tx (radio transmits to repeater input)
   │  ├─ Call → name
   │  ├─ Location → location
   │  ├─ State → state
   │  └─ Modes → mode (detect: FM/DMR/D-STAR/Fusion)
   │
   ├─ Set defaults:
   │  ├─ latitude: 0
   │  ├─ longitude: 0
   │  └─ source: 'fm38'
   │
   └─ Create Repeater objects
      └─ Add to List[Repeater]
         └─ Return to main pipeline
```

## Zone Organization Logic

```
For each Repeater in sorted list:
  idx ← channel number
  
  if repeater.source == 'fm38':
    zone_name = "FM38 - AllStar/IRLP"
  else:
    if repeater.frequency_tx < 174:
      band = "VHF"
    elif repeater.frequency_tx < 400:
      band = "220"
    else:
      band = "UHF"
    zone_name = f"{repeater.state} {band}"
  
  if zone_name not in zones:
    zones[zone_name] = new Zone(zone_name)
  
  zones[zone_name].channels.append(idx)

Result: Organized zones with FM38 separate
```

## Data Model

```
Repeater (from models.py)
├─ name: str           ← From 'Call' column
├─ frequency_tx: float ← From 'Input Freq' column (repeater input)
├─ frequency_rx: float ← From 'Output Freq' column (repeater output)
├─ offset: float       ← Calculated: frequency_tx - frequency_rx
├─ mode: str           ← Detected from 'Modes'
├─ location: str       ← From 'Location' column
├─ state: str          ← From 'State' column
├─ latitude: float     ← 0 for FM38
├─ longitude: float    ← 0 for FM38
├─ source: str         ← 'fm38' for FM38 repeaters ← IDENTIFIES ZONE
├─ notes: str          ← "AllStar/IRLP - {Modes}"
├─ power_watts: int    ← None for FM38
│
└─ DMR-specific (unused for FM38)
   ├─ dmr_color_code: int
   ├─ dmr_timeslot: int
   └─ dmr_talk_groups: List[int]
```

## Zone Structure in Output

```json
{
  "zones": [
    {
      "name": "Wisconsin VHF",
      "channels": [1, 2, 3]
    },
    {
      "name": "Wisconsin UHF",
      "channels": [4, 5, 6, 7]
    },
    {
      "name": "Illinois VHF",
      "channels": [8, 9]
    },
    {
      "name": "FM38 - AllStar/IRLP",
      "channels": [10, 11, 12, 13, ...]
    }
  ],
  "channels": [
    {
      "number": 1,
      "name": "...",
      "frequency_tx": ...,
      ...
    },
    ...
    {
      "number": 10,
      "name": "W9CVA",
      "frequency_tx": 144.51,
      "frequency_rx": 145.11,
      "offset": -0.6,
      "mode": "FM",
      "location": "Meteor",
      "latitude": 0,
      "longitude": 0
    }
  ]
}
```

## CLI Integration

```
radiofoundry_builder.py
├─ Arguments (from argparse):
│  ├─ --repeaterbook FILE      (optional)
│  ├─ --chicagoland FILE       (optional)
│  ├─ --fm38 FILE              (optional) ← NEW
│  ├─ --output FILE
│  ├─ --format {json,csv,qdmr}
│  ├─ --region REGION
│  ├─ --modes MODES
│  ├─ --radio-name NAME
│  ├─ --dmr-id ID
│  └─ --verbose
│
├─ Validation:
│  └─ At least ONE of:
│     ├─ --repeaterbook
│     ├─ --chicagoland
│     └─ --fm38  ← NEW
│
└─ Processing:
   └─ load_csv_files(rb, cc, fm38)  ← NEW 3-param call
```

## Deduplication Logic

```
When merging sources, repeaters are matched by:
  key = (round(frequency_tx, 3), location)

If duplicate found:
  ├─ Compare information completeness
  │  ├─ DMR color code
  │  ├─ DMR timeslot
  │  ├─ DMR talk groups
  │  └─ Power watts
  │
  └─ Keep repeater with more information
     ├─ Merge fields from both
     ├─ Combine sources in note: "source1+source2"
     └─ Keep longer/better name

Result: FM38 can be merged with other sources
        while preserving all data
```

## Example: Merging FM38 + RepeaterBook

```
Input 1 (RepeaterBook):
Repeater("W9CVA", tx=144.51, rx=145.11, loc="Meteor", source="rb")
  
Input 2 (FM38):
Repeater("W9CVA", tx=144.51, rx=145.11, loc="Meteor",
           source="fm38", notes="FM AllStar")

Merge Process:
  1. Find duplicate: (144.51, "Meteor")
  2. Compare info count (both low)
  3. Combine: source = "rb+fm38"
  4. Add FM38 note: "AllStar/IRLP - FM AllStar"
  
Output:
  Single Repeater in "FM38 - AllStar/IRLP" zone
  with combined information
```

## Error Handling

```
load_fm38_csv()
├─ Row parsing errors
│  ├─ Missing column → Warning, skip row
│  ├─ Invalid frequency → Warning, skip row
│  ├─ Invalid state → Warning, skip row
│  └─ Other exception → Warning, skip row
│
└─ Logging
   └─ "Loaded N repeaters from FM38 CSV"
      └─ Even if some rows failed
```

---

## Summary

```
FM38 Integration Pattern:
1. Load FM38 CSV → Repeater objects with source='fm38'
2. Merge with other sources → Deduplicate by freq+location
3. Organize zones → FM38 in "FM38 - AllStar/IRLP" zone
4. Export → JSON/CSV/QDMR with proper zone grouping
```

This architecture keeps FM38 repeaters separate and easy to manage while allowing them to be combined with other sources when needed.
