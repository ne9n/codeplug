"""
Data models for RadioFoundry code plug builder
"""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Repeater:
    """Unified repeater data model"""
    name: str
    frequency_tx: float  # Radio transmit frequency in MHz (repeater input)
    frequency_rx: float  # Radio receive frequency in MHz (repeater output)
    offset: float  # MHz (radio tx - radio rx)
    mode: str  # FM, DMR, D-STAR, Fusion, etc.
    location: str
    state: str
    latitude: float
    longitude: float
    source: str  # 'repeaterbook' or 'chicagoland'
    
    # DMR-specific fields
    dmr_color_code: Optional[int] = None
    dmr_timeslot: Optional[int] = None
    dmr_talk_groups: List[int] = field(default_factory=list)
    
    # Metadata
    power_watts: Optional[int] = None
    notes: str = ""
    
    def __hash__(self):
        """Hash by frequency and location for deduplication"""
        return hash((round(self.frequency_tx, 3), self.location))
    
    def __eq__(self, other):
        """Equality for deduplication"""
        if not isinstance(other, Repeater):
            return False
        return (round(self.frequency_tx, 3) == round(other.frequency_tx, 3) and
                self.location == other.location)


@dataclass
class Contact:
    """DMR Contact"""
    id: int
    name: str
    contact_type: str  # 'Group', 'Individual', 'All'


@dataclass
class RXGroupList:
    """Receive group list for DMR"""
    id: int
    name: str
    contacts: List[int] = field(default_factory=list)


@dataclass
class Zone:
    """Radio zone/bank"""
    name: str
    channels: List[int] = field(default_factory=list)  # Channel numbers


@dataclass
class RadioSettings:
    """General radio settings"""
    name: str = "RadioFoundry"
    dmr_id: int = 0
    dmr_name: str = "User"
