#!/usr/bin/env python3
"""
Example Tuning Script for Toyota 2ZZ-GE
Demonstrates all features and generates optimized maps for Kenyan fuels
"""

from engine_specs import Engine2ZZ, FuelSpecs, TuningLimits
from fuel_maps import FuelMap, InjectorCalculator, FuelTrimCalculator
from ignition_maps import IgnitionMap, KnockDetection
from pops_and_bangs import PopsAndBangs, ExhaustStrategy
from idle_and_throttle import (IdleControl, ThrottleResponse,
                               RevMatchingAssist, LaunchControl)


def example_fuel_tuning():
    """Example: Generate and display fuel maps"""
    print("\n" + "="*70)
    print("FUEL TUNING EXAMPLE - 93 RON PREMIUM FUEL")
    print("="*70)

    # Create fuel map for 93 RON premium fuel
    fuel_map = FuelMap(octane_rating=93)

    # Display the map
    fuel_map.print_map()

    # Get AFR at specific point
    afr_at_wot = fuel_map.get_afr_at_point(rpm=7600, load=100)
    print(f"AFR at peak power (7600 RPM, 100% load): {afr_at_wot:.2f}")

    # Export to CSV
    fuel_map.export_map_csv('example_fuel_map.csv')
    print("✓ Fuel map exported to: example_fuel_map.csv")


def example_ignition_tuning():
    """Example: Generate and display ignition timing maps"""
    print("\n" + "="*70)
    print("IGNITION TIMING EXAMPLE - 93 RON PREMIUM FUEL")
    print("="*70)

    # Create ignition map for 93 RON premium fuel
    ignition_map = IgnitionMap(octane_rating=93)

    # Display the map
    ignition_map.print_map()

    # Example: Calculate timing with corrections
    coolant_temp = 85  # Normal operating temp
    intake_temp = 30   # Typical Kenyan ambient

    correction = ignition_map.calculate_timing_corrections(coolant_temp, intake_temp)
    print(f"\nTiming correction for {coolant_temp}°C coolant, {intake_temp}°C intake: {correction:.1f}°")

    # Export to CSV
    ignition_map.export_map_csv('example_ignition_map.csv')
    print("✓ Ignition map exported to: example_ignition_map.csv")


def example_pops_and_bangs():
    """Example: Configure pops and bangs"""
    print("\n" + "="*70)
    print("POPS AND BANGS EXAMPLE")
    print("="*70)

    # Create exhaust strategy with medium intensity
    exhaust = ExhaustStrategy()
    exhaust.enable_pops_and_bangs(intensity='medium')

    # Simulate engine conditions
    engine_state = {
        'rpm': 5500,
        'tps': 2,           # Throttle closed
        'tps_rate': -50,    # Throttle closing rapidly
        'gear': 3,          # In 3rd gear
        'time_delta': 20,   # 20ms update
        'exhaust_temp': 650,
    }

    # Update and get adjustments
    adjustments = exhaust.update(engine_state)

    print("\nEngine State:")
    print(f"  RPM: {engine_state['rpm']}")
    print(f"  Throttle: {engine_state['tps']}%")
    print(f"  Gear: {engine_state['gear']}")

    print("\nPops and Bangs Adjustments:")
    print(f"  Active: {adjustments.get('active', False)}")
    print(f"  Timing Adjust: {adjustments.get('timing_adjust', 0)}°")
    print(f"  Fuel Multiplier: {adjustments.get('fuel_multiplier', 1.0):.2f}")

    if adjustments.get('active'):
        print("\n💥 POPS AND BANGS ACTIVE! 💥")


def example_throttle_response():
    """Example: Throttle response modes"""
    print("\n" + "="*70)
    print("THROTTLE RESPONSE EXAMPLE")
    print("="*70)

    # Test all throttle modes
    modes = ['eco', 'normal', 'sport', 'track']

    for mode in modes:
        throttle = ThrottleResponse(response_mode=mode)

        print(f"\n{mode.upper()} Mode:")
        print(f"  25% pedal -> {throttle.calculate_throttle_opening(25):.0f}% throttle")
        print(f"  50% pedal -> {throttle.calculate_throttle_opening(50):.0f}% throttle")
        print(f"  75% pedal -> {throttle.calculate_throttle_opening(75):.0f}% throttle")

    # Display sport mode map
    throttle = ThrottleResponse(response_mode='sport')
    print("\n")
    throttle.print_map()


def example_launch_control():
    """Example: Launch control system"""
    print("\n" + "="*70)
    print("LAUNCH CONTROL EXAMPLE")
    print("="*70)

    # Create launch control at 5000 RPM
    launch = LaunchControl(launch_rpm=5000)
    launch.enable()

    # Simulate launch scenario
    print("\nSimulating launch sequence...")

    # Before launch (building RPM)
    result = launch.update(
        rpm=4800,
        tps=100,            # Full throttle
        vehicle_speed=0,    # Stopped
        brake_pressed=True, # Brake pressed
        clutch_depressed=False
    )

    print("\nBuilding RPM (brake pressed, full throttle):")
    print(f"  Current RPM: 4800")
    print(f"  Launch active: {result['active']}")
    print(f"  RPM limit: {result.get('rpm_limit', 'None')}")

    # At launch RPM
    result = launch.update(
        rpm=5100,           # Slightly over launch RPM
        tps=100,
        vehicle_speed=0,
        brake_pressed=True,
        clutch_depressed=False
    )

    print("\nAt launch RPM (limiting):")
    print(f"  Current RPM: 5100")
    print(f"  RPM limit: {result.get('rpm_limit', 'None')}")
    print(f"  Ignition cut: {result.get('ignition_cut', False)}")

    # After launch (releasing brake)
    result = launch.update(
        rpm=5200,
        tps=100,
        vehicle_speed=15,   # Moving
        brake_pressed=False,
        clutch_depressed=False
    )

    print("\nAfter launch (vehicle moving):")
    print(f"  Vehicle speed: 15 km/h")
    print(f"  Launch active: {result['active']}")
    print("  🚀 Launch complete!")


def example_idle_control():
    """Example: Idle control system"""
    print("\n" + "="*70)
    print("IDLE CONTROL EXAMPLE")
    print("="*70)

    # Create idle controller
    idle = IdleControl(target_rpm=850)

    # Simulate cold start
    print("\nCold start scenario (40°C coolant):")
    iac_pos = idle.calculate_iac_position(
        current_rpm=800,    # Below target
        coolant_temp=40,    # Cold
        ac_on=False
    )

    adjusted_target = idle.get_adjusted_target(coolant_temp=40, ac_on=False)
    print(f"  Target RPM: {adjusted_target} (increased for cold start)")
    print(f"  Current RPM: 800")
    print(f"  IAC Position: {iac_pos:.1f}%")

    # Simulate warm engine with A/C
    print("\nWarm engine with A/C (85°C coolant):")
    iac_pos = idle.calculate_iac_position(
        current_rpm=820,
        coolant_temp=85,    # Warm
        ac_on=True          # A/C on
    )

    adjusted_target = idle.get_adjusted_target(coolant_temp=85, ac_on=True)
    print(f"  Target RPM: {adjusted_target} (increased for A/C load)")
    print(f"  Current RPM: 820")
    print(f"  IAC Position: {iac_pos:.1f}%")


def example_knock_detection():
    """Example: Knock detection and protection"""
    print("\n" + "="*70)
    print("KNOCK DETECTION EXAMPLE")
    print("="*70)

    # Create knock detection system
    knock = KnockDetection()

    # Simulate normal operation
    print("\nNormal operation (no knock):")
    retard = knock.process_knock_sensor(
        knock_value=30,  # Below threshold
        rpm=6500,
        load=85
    )
    print(f"  Knock sensor: 30 (threshold: {knock.knock_threshold})")
    print(f"  Timing retard: {retard}°")

    # Simulate knock event
    print("\nKnock detected!")
    retard = knock.process_knock_sensor(
        knock_value=65,  # Above threshold
        rpm=6500,
        load=85
    )
    print(f"  Knock sensor: 65 (threshold: {knock.knock_threshold})")
    print(f"  Timing retard: {retard}° (RETARDING TO PROTECT ENGINE)")

    # Simulate recovery
    print("\nRecovery (no more knock):")
    for i in range(5):
        retard = knock.process_knock_sensor(
            knock_value=25,
            rpm=6500,
            load=85
        )
        print(f"  Step {i+1}: Retard = {retard:.1f}° (gradually recovering)")


def example_complete_tune():
    """Example: Complete tuning scenario for 93 RON"""
    print("\n" + "="*70)
    print("COMPLETE TUNING EXAMPLE - STREET TUNE FOR 93 RON")
    print("="*70)

    print("\nGenerating complete street tune for:")
    print("  Vehicle: Toyota Celica GT-S (2ZZ-GE)")
    print("  Fuel: 93 RON Premium (Kenya)")
    print("  Application: Street/Daily driving with sporty character")
    print("  Altitude: Nairobi (1,795m)")

    # Generate maps
    fuel_map = FuelMap(octane_rating=93)
    ignition_map = IgnitionMap(octane_rating=93)

    # Configure features
    throttle = ThrottleResponse(response_mode='sport')
    launch = LaunchControl(launch_rpm=4500)  # Conservative for street
    launch.enable()

    # Mild pops for fun (but not damaging)
    exhaust = ExhaustStrategy()
    exhaust.enable_pops_and_bangs(intensity='mild')

    print("\n✓ Fuel map generated (optimized for power and efficiency)")
    print("✓ Ignition map generated (aggressive but safe timing)")
    print("✓ Throttle response: SPORT mode")
    print("✓ Launch control: 4500 RPM (street tires)")
    print("✓ Pops and bangs: MILD intensity")

    # Display key calibration points
    print("\nKey Calibration Points:")
    print("\nFuel (AFR):")
    print(f"  Idle: {fuel_map.get_afr_at_point(850, 10):.2f}")
    print(f"  Cruise (3000 RPM, 30%): {fuel_map.get_afr_at_point(3000, 30):.2f}")
    print(f"  WOT @ 4000 RPM: {fuel_map.get_afr_at_point(4000, 100):.2f}")
    print(f"  WOT @ 7600 RPM (peak power): {fuel_map.get_afr_at_point(7600, 100):.2f}")

    print("\nIgnition (degrees BTDC):")
    print(f"  Idle: {ignition_map.timing_map[0, 1]:.1f}°")
    print(f"  Cruise (3000 RPM, 30%): {ignition_map.timing_map[5, 3]:.1f}°")
    print(f"  WOT @ 4000 RPM: {ignition_map.timing_map[7, -1]:.1f}°")
    print(f"  WOT @ 7600 RPM: {ignition_map.timing_map[14, -1]:.1f}°")

    # Export everything
    print("\nExporting tuning files...")
    fuel_map.export_map_csv('street_tune_93ron_fuel.csv')
    ignition_map.export_map_csv('street_tune_93ron_ignition.csv')

    print("\n✓ Complete street tune generated successfully!")
    print("\nFiles created:")
    print("  - street_tune_93ron_fuel.csv")
    print("  - street_tune_93ron_ignition.csv")

    print("\n⚠️  IMPORTANT:")
    print("  • Test all features safely")
    print("  • Monitor coolant and intake temps")
    print("  • Listen for knock")
    print("  • Use only 93 RON fuel")
    print("  • Have fun! 🏁")


def main():
    """Run all examples"""
    print("""
╔═══════════════════════════════════════════════════════════════╗
║     TOYOTA 2ZZ-GE TUNING SOFTWARE - EXAMPLE DEMONSTRATIONS    ║
║     Optimized for Kenyan Fuels (91-93 RON)                    ║
╚═══════════════════════════════════════════════════════════════╝
    """)

    try:
        # Run all examples
        example_fuel_tuning()
        example_ignition_tuning()
        example_pops_and_bangs()
        example_throttle_response()
        example_launch_control()
        example_idle_control()
        example_knock_detection()
        example_complete_tune()

        print("\n" + "="*70)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("="*70)
        print("\nCheck the generated CSV files and console output.")
        print("Ready to create your own custom tune!\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
