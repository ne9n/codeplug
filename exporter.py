"""
RadioFoundry code plug exporter

Generates code plug files in RadioFoundry-compatible formats.
"""
import json
from typing import List, Dict, Optional
from models import Repeater, Contact, RXGroupList, Zone, RadioSettings
from datetime import datetime


class RadioFoundryExporter:
    """Export repeater data to RadioFoundry code plug formats"""
    
    def __init__(self, repeaters: List[Repeater], settings: RadioSettings = None,
                 contact_names: Optional[Dict[int, str]] = None):
        self.repeaters = repeaters
        self.settings = settings or RadioSettings()
        self.contact_names = contact_names or {}
        self.contacts: Dict[int, Contact] = {}
        self.rx_lists: Dict[int, RXGroupList] = {}
        self.zones: Dict[str, Zone] = {}
        self._prepare_contacts_and_groups()
    
    def _prepare_contacts_and_groups(self):
        """Create contacts and RX groups from DMR talk groups"""
        contact_id = 1000
        list_id = 1
        
        # Create contacts from all unique DMR talk groups
        all_talkgroups = set()
        for repeater in self.repeaters:
            all_talkgroups.update(repeater.dmr_talk_groups)
        
        for tg_id in sorted(all_talkgroups):
            self.contacts[tg_id] = Contact(
                id=tg_id,
                name=self.contact_names.get(tg_id, f"TG {tg_id}"),
                contact_type='Group'
            )
    
    def _organize_zones(self):
        """Organize repeaters into zones by source/state/frequency band"""
        self.zones.clear()
        
        for idx, repeater in enumerate(self.repeaters, 1):
            # Create separate zone for FM38 repeaters
            if repeater.source == 'fm38':
                zone_name = "FM38 - AllStar/IRLP"
            else:
                # Zone name: State + Band for other repeaters
                if repeater.frequency_tx < 174:
                    band = "VHF"
                elif repeater.frequency_tx < 400:
                    band = "220"
                else:
                    band = "UHF"
                
                zone_name = f"{repeater.state} {band}".strip()
            
            if zone_name not in self.zones:
                self.zones[zone_name] = Zone(name=zone_name)
            
            self.zones[zone_name].channels.append(idx)
    
    def to_json(self) -> str:
        """
        Export to JSON format (RadioFoundry native format).
        
        This is a simplified JSON representation that can be imported
        into RadioFoundry or other tools.
        """
        self._organize_zones()
        
        # Build channel list
        channels = []
        for idx, repeater in enumerate(self.repeaters, 1):
            channel = {
                "number": idx,
                "name": repeater.name[:16],  # RadioFoundry limit
                "frequency_tx": repeater.frequency_tx,
                "frequency_rx": repeater.frequency_rx,
                "offset": repeater.offset,
                "mode": repeater.mode,
                "power": repeater.power_watts or "High",
                "location": repeater.location,
                "latitude": repeater.latitude,
                "longitude": repeater.longitude,
            }
            
            # DMR-specific
            if repeater.mode == "DMR":
                channel["color_code"] = repeater.dmr_color_code if repeater.dmr_color_code is not None else 1
                channel["timeslot"] = repeater.dmr_timeslot or 1
                if repeater.dmr_talk_groups:
                    channel["contact"] = repeater.dmr_talk_groups[0]
            
            channels.append(channel)
        
        # Build contacts list
        contacts_list = []
        for contact in self.contacts.values():
            contacts_list.append({
                "id": contact.id,
                "name": contact.name,
                "type": contact.contact_type
            })
        
        # Build zones list
        zones_list = []
        for zone in self.zones.values():
            zones_list.append({
                "name": zone.name,
                "channels": zone.channels
            })
        
        # Build the codeplug structure
        codeplug = {
            "version": "1.0",
            "metadata": {
                "created": datetime.now().isoformat(),
                "tool": "RadioFoundry Code Plug Builder",
                "radio_name": self.settings.name,
                "dmr_id": self.settings.dmr_id
            },
            "channels": channels,
            "zones": zones_list,
            "contacts": contacts_list
        }
        
        return json.dumps(codeplug, indent=2)
    
    def to_csv(self) -> str:
        """Export to CSV format for easy review/editing"""
        lines = []
        
        # Header
        lines.append("Channel,Name,TX (MHz),RX (MHz),Offset,Mode,Location,State,Lat,Lon,DMR CC,DMR TS,DMR Contact")
        
        # Channels
        for idx, repeater in enumerate(self.repeaters, 1):
            dmr_cc = repeater.dmr_color_code or ""
            dmr_ts = repeater.dmr_timeslot or ""
            dmr_contact = repeater.dmr_talk_groups[0] if repeater.dmr_talk_groups else ""
            
            line = (f"{idx},"
                   f"{repeater.name},"
                   f"{repeater.frequency_tx:.5f},"
                   f"{repeater.frequency_rx:.5f},"
                   f"{repeater.offset:.5f},"
                   f"{repeater.mode},"
                   f"{repeater.location},"
                   f"{repeater.state},"
                   f"{repeater.latitude},"
                   f"{repeater.longitude},"
                   f"{dmr_cc},"
                   f"{dmr_ts},"
                   f"{dmr_contact}")
            lines.append(line)
        
        return "\n".join(lines)
    
    def to_qdmr(self) -> Dict:
        """
        Export to qdmr-compatible format.
        
        Returns dictionary that can be serialized to qdmr codeplug format.
        This is a placeholder for the qdmr format structure.
        """
        self._organize_zones()
        
        channels = []
        for idx, repeater in enumerate(self.repeaters, 1):
            channel = {
                "number": idx,
                "name": repeater.name[:16],
                "rxfreq": repeater.frequency_rx,
                "txfreq": repeater.frequency_tx,
                "power": "High",  # Could be parameterized
                "scan": True
            }
            
            if repeater.mode == "DMR":
                channel["type"] = "DMR"
                channel["color_code"] = repeater.dmr_color_code or 1
                channel["timeslot"] = repeater.dmr_timeslot or 1
                if repeater.dmr_talk_groups:
                    channel["contact"] = repeater.dmr_talk_groups[0]
            else:
                channel["type"] = "FM"
            
            channels.append(channel)
        
        return {
            "channels": channels,
            "zones": [{"name": z.name, "channels": z.channels} for z in self.zones.values()],
            "contacts": [{"id": c.id, "name": c.name, "type": c.contact_type} for c in self.contacts.values()]
        }


def export_codeplug(repeaters: List[Repeater], output_path: str, format_type: str = "json",
                    settings: RadioSettings = None,
                    contact_names: Optional[Dict[int, str]] = None):
    """
    Export repeaters to code plug file.
    
    Args:
        repeaters: List of repeaters to export
        output_path: Output file path
        format_type: 'json', 'csv', or 'qdmr'
        settings: Optional RadioSettings
    """
    exporter = RadioFoundryExporter(repeaters, settings, contact_names)
    
    if format_type.lower() == "json":
        content = exporter.to_json()
    elif format_type.lower() == "csv":
        content = exporter.to_csv()
    elif format_type.lower() == "qdmr":
        content = json.dumps(exporter.to_qdmr(), indent=2)
    else:
        raise ValueError(f"Unsupported format: {format_type}")
    
    with open(output_path, 'w') as f:
        f.write(content)
    
    print(f"Exported {len(repeaters)} repeaters to {output_path} ({format_type})")
