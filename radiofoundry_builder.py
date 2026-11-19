#!/usr/bin/env python3
"""
RadioFoundry Code Plug Builder

Converts repeater data from CSV exports (RepeaterBook, Chicago Control Center)
into RadioFoundry-compatible code plug files.

Usage:
    python radiofoundry_builder.py --repeaterbook rb.csv --chicagoland cc.csv --output codeplug.json
"""

import argparse
import sys
from loader import load_csv_files
from normalizer import normalize_all_data
from exporter import export_codeplug
from models import RadioSettings


def main():
    parser = argparse.ArgumentParser(
        description="Convert repeater CSV data to RadioFoundry code plug",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with both sources
  python radiofoundry_builder.py --repeaterbook rb.csv --chicagoland cc.csv --output codeplug.json
  
  # Filter by region and modes
  python radiofoundry_builder.py --repeaterbook rb.csv --region Illinois --modes DMR,FM --output codeplug.json
  
  # Export to CSV for review
  python radiofoundry_builder.py --chicagoland cc.csv --format csv --output repeaters.csv
        """
    )
    
    parser.add_argument('--repeaterbook', help='RepeaterBook CSV export file')
    parser.add_argument('--chicagoland', help='Chicago Control Center CSV export file')
    parser.add_argument('--fm38', help='FM38 (AllStar/IRLP) CSV export file')
    parser.add_argument('--output', default='codeplug.json', help='Output file path (default: codeplug.json)')
    parser.add_argument('--format', default='json', choices=['json', 'csv', 'qdmr'],
                       help='Output format (default: json)')
    parser.add_argument('--region', help='Filter by region/state (e.g., Illinois)')
    parser.add_argument('--modes', help='Filter by modes, comma-separated (e.g., DMR,FM)')
    parser.add_argument('--radio-name', default='RadioFoundry', help='Radio name in codeplug (default: RadioFoundry)')
    parser.add_argument('--dmr-id', type=int, default=0, help='DMR ID in codeplug (default: 0)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    # Validate input
    if not args.repeaterbook and not args.chicagoland and not args.fm38:
        parser.error("At least one of --repeaterbook, --chicagoland, or --fm38 must be specified")
    
    if args.verbose:
        print("[*] Loading CSV files...")
    
    try:
        # Load CSV files
        rb_repeaters, cc_repeaters, fm38_repeaters = load_csv_files(args.repeaterbook, args.chicagoland, args.fm38)
        
        # Parse mode filter
        modes_filter = None
        if args.modes:
            modes_filter = [m.strip() for m in args.modes.split(',')]
        
        if args.verbose:
            print(f"[*] Loaded {len(rb_repeaters)} from RepeaterBook, {len(cc_repeaters)} from Chicago Control Center, {len(fm38_repeaters)} from FM38")
        
        # Normalize and deduplicate
        if args.verbose:
            print("[*] Normalizing and deduplicating data...")
        
        repeaters = normalize_all_data(rb_repeaters, cc_repeaters, fm38_repeaters, args.region, modes_filter)
        
        # Create settings
        settings = RadioSettings(name=args.radio_name, dmr_id=args.dmr_id)
        
        # Export
        if args.verbose:
            print(f"[*] Exporting to {args.output} as {args.format}...")
        
        export_codeplug(repeaters, args.output, args.format, settings)
        
        if args.verbose:
            print(f"[+] Success! Code plug created: {args.output}")
        else:
            print(f"Created: {args.output}")
        
        return 0
        
    except FileNotFoundError as e:
        print(f"Error: File not found: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
