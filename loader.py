"""
CSV loader for RepeaterBook and Chicago Control Center data
"""
import pandas as pd
from typing import List, Tuple
from models import Repeater


def load_repeaterbook_csv(filepath: str) -> List[Repeater]:
    """
    Load RepeaterBook CSV export.
    
    Expected columns: name, frequency_tx, frequency_rx, offset, mode, location, state, latitude, longitude
    """
    df = pd.read_csv(filepath)
    repeaters = []
    
    for _, row in df.iterrows():
        try:
            # Calculate offset if not provided
            offset = row.get('offset', row['frequency_tx'] - row['frequency_rx'])
            if pd.isna(offset):
                offset = row['frequency_tx'] - row['frequency_rx']
            
            repeater = Repeater(
                name=str(row['name']).strip(),
                frequency_tx=float(row['frequency_tx']),
                frequency_rx=float(row['frequency_rx']),
                offset=float(offset),
                mode=str(row.get('mode', 'FM')).strip().upper(),
                location=str(row.get('location', '')).strip(),
                state=str(row.get('state', '')).strip(),
                latitude=float(row.get('latitude', 0)),
                longitude=float(row.get('longitude', 0)),
                source='repeaterbook',
                notes=str(row.get('notes', ''))
            )
            repeaters.append(repeater)
        except Exception as e:
            print(f"Warning: Skipped row in RepeaterBook CSV: {e}")
            continue
    
    print(f"Loaded {len(repeaters)} repeaters from RepeaterBook CSV")
    return repeaters


def load_chicagoland_csv(filepath: str) -> List[Repeater]:
    """
    Load Chicago Control Center CSV export.
    
    Expected columns: name, frequency_tx, frequency_rx, mode, location, state, latitude, longitude, 
                      dmr_color_code, dmr_timeslot, dmr_talk_groups
    """
    df = pd.read_csv(filepath)
    repeaters = []
    
    for _, row in df.iterrows():
        try:
            # Parse DMR talk groups (comma-separated list)
            dmr_talk_groups = []
            if pd.notna(row.get('dmr_talk_groups')):
                try:
                    tg_str = str(row['dmr_talk_groups']).strip()
                    if tg_str:
                        dmr_talk_groups = [int(x.strip()) for x in tg_str.split(',')]
                except:
                    pass
            
            repeater = Repeater(
                name=str(row['name']).strip(),
                frequency_tx=float(row['frequency_tx']),
                frequency_rx=float(row['frequency_rx']),
                offset=float(row['frequency_tx'] - row['frequency_rx']),
                mode=str(row.get('mode', 'DMR')).strip().upper(),
                location=str(row.get('location', '')).strip(),
                state=str(row.get('state', '')).strip(),
                latitude=float(row.get('latitude', 0)),
                longitude=float(row.get('longitude', 0)),
                source='chicagoland',
                dmr_color_code=int(row['dmr_color_code']) if pd.notna(row.get('dmr_color_code')) else None,
                dmr_timeslot=int(row['dmr_timeslot']) if pd.notna(row.get('dmr_timeslot')) else None,
                dmr_talk_groups=dmr_talk_groups,
                notes=str(row.get('notes', ''))
            )
            repeaters.append(repeater)
        except Exception as e:
            print(f"Warning: Skipped row in Chicago Control Center CSV: {e}")
            continue
    
    print(f"Loaded {len(repeaters)} repeaters from Chicago Control Center CSV")
    return repeaters


def load_fm38_csv(filepath: str) -> List[Repeater]:
    """
    Load FM38 (AllStar/IRLP) repeater CSV data.
    
    Output Freq is the repeater's transmit frequency (radio RX); Input Freq is
    the repeater's receive frequency (radio TX).
    Expected columns: Output Freq, Input Freq, Offset, Uplink Tone, Downlink Tone,
                      Call, Location, County, State, Modes, Digital Access
    """
    df = pd.read_csv(filepath)
    repeaters = []
    
    for _, row in df.iterrows():
        try:
            # FM38 frequencies are named from the repeater's perspective.
            repeater_output = float(row.get('Output Freq', 0))
            repeater_input = float(row.get('Input Freq', 0))
            offset = repeater_input - repeater_output
            
            # Parse mode string - could contain multiple modes like "FM AllStar"
            modes_str = str(row.get('Modes', 'FM')).strip()
            mode = 'FM'  # Default to FM
            if 'DMR' in modes_str.upper():
                mode = 'DMR'
            elif 'D-STAR' in modes_str.upper():
                mode = 'D-STAR'
            elif 'FUSION' in modes_str.upper():
                mode = 'FUSION'
            
            repeater = Repeater(
                name=str(row.get('Call', 'FM38')).strip(),
                frequency_tx=repeater_input,
                frequency_rx=repeater_output,
                offset=offset,
                mode=mode,
                location=str(row.get('Location', '')).strip(),
                state=str(row.get('State', '')).strip(),
                latitude=float(row.get('latitude', 0)) if 'latitude' in df.columns else 0,
                longitude=float(row.get('longitude', 0)) if 'longitude' in df.columns else 0,
                source='fm38',
                notes=f"AllStar/IRLP - {modes_str}"
            )
            repeaters.append(repeater)
        except Exception as e:
            print(f"Warning: Skipped row in FM38 CSV: {e}")
            continue
    
    print(f"Loaded {len(repeaters)} repeaters from FM38 CSV")
    return repeaters


def load_csv_files(repeaterbook_path: str = None, chicagoland_path: str = None, 
                   fm38_path: str = None) -> Tuple[List[Repeater], List[Repeater], List[Repeater]]:
    """
    Load CSV files and return lists of repeaters.
    
    Returns:
        (repeaterbook_repeaters, chicagoland_repeaters, fm38_repeaters)
    """
    rb_repeaters = []
    cc_repeaters = []
    fm38_repeaters = []
    
    if repeaterbook_path:
        rb_repeaters = load_repeaterbook_csv(repeaterbook_path)
    
    if chicagoland_path:
        cc_repeaters = load_chicagoland_csv(chicagoland_path)
    
    if fm38_path:
        fm38_repeaters = load_fm38_csv(fm38_path)
    
    return rb_repeaters, cc_repeaters, fm38_repeaters
