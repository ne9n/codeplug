"""
Data normalization and deduplication
"""
from typing import List, Dict
from models import Repeater


def deduplicate_repeaters(repeaters: List[Repeater]) -> List[Repeater]:
    """
    Remove duplicate repeaters by frequency and location.
    If duplicates exist, prefer the one with more data (DMR info, etc.)
    """
    seen = {}
    
    for repeater in repeaters:
        key = (round(repeater.frequency_tx, 3), repeater.location)
        
        if key not in seen:
            seen[key] = repeater
        else:
            # Keep the repeater with more information
            existing = seen[key]
            
            # Count info fields
            new_info = sum([
                repeater.dmr_color_code is not None,
                repeater.dmr_timeslot is not None,
                len(repeater.dmr_talk_groups) > 0,
                repeater.power_watts is not None
            ])
            
            existing_info = sum([
                existing.dmr_color_code is not None,
                existing.dmr_timeslot is not None,
                len(existing.dmr_talk_groups) > 0,
                existing.power_watts is not None
            ])
            
            if new_info > existing_info:
                # Merge: use new repeater but keep existing name if better
                merged = Repeater(
                    name=existing.name if len(existing.name) > len(repeater.name) else repeater.name,
                    frequency_tx=repeater.frequency_tx,
                    frequency_rx=repeater.frequency_rx,
                    offset=repeater.offset,
                    mode=repeater.mode if repeater.mode != 'FM' else existing.mode,  # Prefer non-FM
                    location=repeater.location,
                    state=repeater.state or existing.state,
                    latitude=repeater.latitude or existing.latitude,
                    longitude=repeater.longitude or existing.longitude,
                    source=f"{existing.source}+{repeater.source}",
                    dmr_color_code=repeater.dmr_color_code or existing.dmr_color_code,
                    dmr_timeslot=repeater.dmr_timeslot or existing.dmr_timeslot,
                    dmr_talk_groups=repeater.dmr_talk_groups or existing.dmr_talk_groups,
                    power_watts=repeater.power_watts or existing.power_watts,
                    notes=f"{existing.notes} / {repeater.notes}".strip()
                )
                seen[key] = merged
    
    return list(seen.values())


def filter_by_region(repeaters: List[Repeater], region: str) -> List[Repeater]:
    """Filter repeaters by state/region"""
    return [r for r in repeaters if region.lower() in r.state.lower()]


def filter_by_modes(repeaters: List[Repeater], modes: List[str]) -> List[Repeater]:
    """Filter repeaters by mode"""
    modes_upper = [m.upper() for m in modes]
    return [r for r in repeaters if r.mode in modes_upper]


def normalize_all_data(rb_repeaters: List[Repeater], cc_repeaters: List[Repeater],
                       fm38_repeaters: List[Repeater] = None,
                       region: str = None, modes: List[str] = None) -> List[Repeater]:
    """
    Normalize and merge data from all sources.
    
    Returns:
        Merged and deduplicated list of repeaters
    """
    # Combine all sources
    all_repeaters = rb_repeaters + cc_repeaters
    if fm38_repeaters:
        all_repeaters.extend(fm38_repeaters)
    
    # Apply filters
    if region:
        all_repeaters = filter_by_region(all_repeaters, region)
    
    if modes:
        all_repeaters = filter_by_modes(all_repeaters, modes)
    
    # Deduplicate
    deduped = deduplicate_repeaters(all_repeaters)
    
    # Sort by frequency
    deduped.sort(key=lambda r: r.frequency_tx)
    
    print(f"After normalization: {len(deduped)} unique repeaters")
    
    return deduped
