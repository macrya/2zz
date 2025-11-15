#!/usr/bin/env python3
"""
Toyota 2ZZ-GE Engine Tuning Software - Command Line Interface
Quick access to tuning maps and export functionality
"""

import argparse
import sys
import json
from engine_specs import Engine2ZZ, FuelSpecs, TuningLimits
from fuel_maps import FuelMap
from ignition_maps import IgnitionMap
from pops_and_bangs import PopsAndBangs, ExhaustStrategy
from idle_and_throttle import ThrottleResponse, LaunchControl


def print_banner():
    """Print application banner"""
    banner = """
╔═══════════════════════════════════════════════════════════════╗
║     TOYOTA 2ZZ-GE ENGINE TUNING SOFTWARE v1.0                ║
║     Optimized for Kenyan Fuels (91-93 RON)                    ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def generate_maps(octane, output_dir='.'):
    """
    Generate and export all tuning maps

    Args:
        octane: Fuel octane rating (91 or 93)
        output_dir: Output directory for maps
    """
    print(f"\nGenerating tuning maps for {octane} RON fuel...")

    # Create maps
    fuel_map = FuelMap(octane_rating=octane)
    ignition_map = IgnitionMap(octane_rating=octane)

    # Export to CSV
    fuel_file = f"{output_dir}/fuel_map_{octane}RON.csv"
    ignition_file = f"{output_dir}/ignition_map_{octane}RON.csv"

    fuel_map.export_map_csv(fuel_file)
    ignition_map.export_map_csv(ignition_file)

    # Export to JSON for ECU flashing
    export_json_maps(fuel_map, ignition_map, octane, output_dir)

    print(f"\n✓ Fuel map exported to: {fuel_file}")
    print(f"✓ Ignition map exported to: {ignition_file}")
    print(f"✓ JSON map exported to: {output_dir}/tune_{octane}RON.json")


def export_json_maps(fuel_map, ignition_map, octane, output_dir='.'):
    """
    Export maps in JSON format for ECU flashing

    Args:
        fuel_map: FuelMap object
        ignition_map: IgnitionMap object
        octane: Fuel octane rating
        output_dir: Output directory
    """
    tune_data = {
        'version': '1.0',
        'engine': '2ZZ-GE',
        'octane_rating': octane,
        'fuel_map': {
            'rpm_points': fuel_map.rpm_points,
            'load_points': fuel_map.load_points,
            'afr_values': fuel_map.afr_map.tolist(),
            'lambda_values': fuel_map.lambda_map.tolist(),
        },
        'ignition_map': {
            'rpm_points': ignition_map.rpm_points,
            'load_points': ignition_map.load_points,
            'timing_values': ignition_map.timing_map.tolist(),
        },
        'limits': {
            'max_rpm': TuningLimits.SOFT_LIMITER,
            'max_boost': 0,  # NA engine
            'min_afr': TuningLimits.MIN_AFR,
            'max_afr': TuningLimits.MAX_AFR,
        }
    }

    json_file = f"{output_dir}/tune_{octane}RON.json"
    with open(json_file, 'w') as f:
        json.dump(tune_data, f, indent=2)


def display_fuel_map(octane):
    """Display fuel map to console"""
    fuel_map = FuelMap(octane_rating=octane)
    fuel_map.print_map()


def display_ignition_map(octane):
    """Display ignition timing map to console"""
    ignition_map = IgnitionMap(octane_rating=octane)
    ignition_map.print_map()


def display_engine_info():
    """Display engine specifications"""
    print("\n" + "="*70)
    print("TOYOTA 2ZZ-GE ENGINE SPECIFICATIONS")
    print("="*70)
    print(f"Displacement:          {Engine2ZZ.DISPLACEMENT}L")
    print(f"Cylinders:             {Engine2ZZ.CYLINDERS}")
    print(f"Bore x Stroke:         {Engine2ZZ.BORE}mm x {Engine2ZZ.STROKE}mm")
    print(f"Compression Ratio:     {Engine2ZZ.COMPRESSION_RATIO}:1")
    print(f"Redline:               {Engine2ZZ.REDLINE} RPM")
    print(f"VVTL-i Engagement:     {Engine2ZZ.LIFT_ENGAGEMENT_RPM} RPM")
    print(f"Injector Size:         {Engine2ZZ.INJECTOR_SIZE} cc/min")
    print(f"Fuel Pressure:         {Engine2ZZ.FUEL_PRESSURE} bar")
    print("="*70)
    print("\nKENYAN FUEL SPECIFICATIONS")
    print("="*70)
    print(f"Regular Fuel:          {FuelSpecs.FUEL_GRADES['regular']['octane']} RON")
    print(f"Premium Fuel:          {FuelSpecs.FUEL_GRADES['premium']['octane']} RON")
    print(f"Recommended:           {FuelSpecs.FUEL_GRADES['premium']['octane']} RON (Premium)")
    print("="*70 + "\n")


def display_tuning_guide():
    """Display quick tuning guide"""
    guide = """
╔═══════════════════════════════════════════════════════════════╗
║                    QUICK TUNING GUIDE                         ║
╚═══════════════════════════════════════════════════════════════╝

1. FUEL SELECTION
   • Use 93 RON (Premium) for maximum power
   • Use 91 RON (Regular) for conservative tuning
   • Never use fuel below 91 RON

2. AIR-FUEL RATIO TARGETS
   • Idle: 14.7 (stoichiometric)
   • Cruise: 15.5 (lean for economy)
   • WOT: 12.0-12.5 (rich for power)
   • Never go leaner than 12.0 at WOT!

3. IGNITION TIMING
   • 93 RON: Up to 32° advance at cruise
   • 91 RON: Max 28° advance (conservative)
   • Reduce timing if knock is detected
   • WOT timing: 24-28° depending on RPM

4. VVTL-i OPTIMIZATION
   • Stock engagement: 6000 RPM
   • Can adjust 5500-6500 RPM range
   • Peak power: 7600 RPM
   • Redline: 8200 RPM (8500 hard limit)

5. POPS AND BANGS
   • Timing retard: 20-30° on overrun
   • Minimum RPM: 3000-3500
   • Monitor exhaust temps!
   • Can damage catalytic converter

6. SAFETY LIMITS
   • Max coolant temp: 95°C
   • Max intake temp: 50°C
   • Max exhaust temp: 900°C
   • Watch for engine knock!

7. TESTING PROCEDURE
   a) Start with conservative settings
   b) Test on dyno or safe road
   c) Monitor all temps and knock
   d) Increase timing/fuel gradually
   e) Back off if any issues

╔═══════════════════════════════════════════════════════════════╗
║  ⚠️  ALWAYS TUNE CONSERVATIVELY - ENGINE SAFETY FIRST!  ⚠️   ║
╚═══════════════════════════════════════════════════════════════╝
"""
    print(guide)


def interactive_mode():
    """Interactive tuning mode"""
    print("\n=== INTERACTIVE TUNING MODE ===\n")

    # Get octane selection
    print("Select fuel octane rating:")
    print("1. 91 RON (Regular)")
    print("2. 93 RON (Premium) - Recommended")

    choice = input("\nEnter choice (1 or 2): ").strip()
    octane = 93 if choice == '2' else 91

    print(f"\nUsing {octane} RON fuel\n")

    while True:
        print("\n=== MAIN MENU ===")
        print("1. View engine specifications")
        print("2. Display fuel map")
        print("3. Display ignition map")
        print("4. Generate and export all maps")
        print("5. Configure pops and bangs")
        print("6. Configure throttle response")
        print("7. View tuning guide")
        print("8. Exit")

        choice = input("\nEnter choice: ").strip()

        if choice == '1':
            display_engine_info()
        elif choice == '2':
            display_fuel_map(octane)
        elif choice == '3':
            display_ignition_map(octane)
        elif choice == '4':
            output_dir = input("Enter output directory (default: current): ").strip() or '.'
            generate_maps(octane, output_dir)
        elif choice == '5':
            configure_pops_and_bangs()
        elif choice == '6':
            configure_throttle_response()
        elif choice == '7':
            display_tuning_guide()
        elif choice == '8':
            print("\nExiting... Happy tuning!")
            break
        else:
            print("Invalid choice!")


def configure_pops_and_bangs():
    """Configure pops and bangs settings"""
    print("\n=== POPS AND BANGS CONFIGURATION ===")
    print("⚠️  WARNING: Can damage catalytic converter!\n")

    print("Select intensity:")
    print("1. Mild (subtle pops)")
    print("2. Medium (moderate bangs)")
    print("3. Aggressive (loud bangs)")

    choice = input("\nEnter choice (1-3): ").strip()

    intensity_map = {'1': 'mild', '2': 'medium', '3': 'aggressive'}
    intensity = intensity_map.get(choice, 'medium')

    pops = PopsAndBangs(intensity=intensity)
    pops.enable()

    status = pops.get_status()
    print(f"\nPops and Bangs configured:")
    print(f"  Intensity: {status['intensity']}")
    print(f"  Timing retard: {status['settings']['timing_retard']}°")
    print(f"  Min RPM: {status['settings']['min_rpm']}")
    print(f"  Fuel cut delay: {status['settings']['fuel_cut_delay']}ms")


def configure_throttle_response():
    """Configure throttle response"""
    print("\n=== THROTTLE RESPONSE CONFIGURATION ===")

    print("Select mode:")
    print("1. Eco (gradual)")
    print("2. Normal (linear)")
    print("3. Sport (aggressive)")
    print("4. Track (maximum)")

    choice = input("\nEnter choice (1-4): ").strip()

    mode_map = {'1': 'eco', '2': 'normal', '3': 'sport', '4': 'track'}
    mode = mode_map.get(choice, 'sport')

    throttle = ThrottleResponse(response_mode=mode)
    throttle.print_map()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Toyota 2ZZ-GE Engine Tuning Software',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --info                    # Show engine info
  %(prog)s --generate 93             # Generate maps for 93 RON
  %(prog)s --fuel-map 91             # Display fuel map for 91 RON
  %(prog)s --ignition-map 93         # Display ignition map for 93 RON
  %(prog)s --interactive             # Interactive mode
  %(prog)s --guide                   # Show tuning guide
        """
    )

    parser.add_argument('--info', action='store_true',
                       help='Display engine specifications')
    parser.add_argument('--generate', type=int, choices=[91, 93],
                       metavar='OCTANE',
                       help='Generate and export maps (91 or 93 RON)')
    parser.add_argument('--fuel-map', type=int, choices=[91, 93],
                       metavar='OCTANE',
                       help='Display fuel map for specified octane')
    parser.add_argument('--ignition-map', type=int, choices=[91, 93],
                       metavar='OCTANE',
                       help='Display ignition map for specified octane')
    parser.add_argument('--output', type=str, default='.',
                       help='Output directory for generated maps')
    parser.add_argument('--interactive', action='store_true',
                       help='Run in interactive mode')
    parser.add_argument('--guide', action='store_true',
                       help='Display tuning guide')
    parser.add_argument('--gui', action='store_true',
                       help='Launch GUI application')

    args = parser.parse_args()

    print_banner()

    # No arguments - show help
    if len(sys.argv) == 1:
        parser.print_help()
        return

    # Process arguments
    if args.info:
        display_engine_info()

    if args.fuel_map:
        display_fuel_map(args.fuel_map)

    if args.ignition_map:
        display_ignition_map(args.ignition_map)

    if args.generate:
        generate_maps(args.generate, args.output)

    if args.guide:
        display_tuning_guide()

    if args.interactive:
        interactive_mode()

    if args.gui:
        print("\nLaunching GUI application...")
        from tuning_gui import main as gui_main
        gui_main()


if __name__ == "__main__":
    main()
