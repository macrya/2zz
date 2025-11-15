"""
Ignition Timing Maps for Toyota 2ZZ-GE
Optimized for maximum power with Kenyan fuels (91-93 RON)
Includes knock protection and timing advance strategies
"""

import numpy as np
from engine_specs import Engine2ZZ, FuelSpecs, TuningLimits


class IgnitionMap:
    """Ignition timing map generator and manager"""

    def __init__(self, octane_rating=93):
        """
        Initialize ignition map for specific octane rating

        Args:
            octane_rating: Fuel octane (RON) - 91 or 93 for Kenya
        """
        self.octane = octane_rating
        self.rpm_points = Engine2ZZ.get_rpm_breakpoints()
        self.load_points = Engine2ZZ.get_load_breakpoints()

        # Octane-specific timing limits
        if octane_rating >= 93:
            self.max_timing = 32  # More aggressive for premium
        else:
            self.max_timing = 28  # Conservative for regular

        # Initialize maps
        self.timing_map = self._generate_timing_map()
        self.knock_retard_map = np.zeros((len(self.rpm_points), len(self.load_points)))

    def _generate_timing_map(self):
        """
        Generate ignition timing map optimized for maximum power

        Returns:
            2D numpy array [RPM x Load] of timing values (degrees BTDC)
        """
        rpm_count = len(self.rpm_points)
        load_count = len(self.load_points)

        timing_map = np.zeros((rpm_count, load_count))

        for i, rpm in enumerate(self.rpm_points):
            for j, load in enumerate(self.load_points):
                timing_map[i, j] = self._calculate_optimal_timing(rpm, load)

        return timing_map

    def _calculate_optimal_timing(self, rpm, load):
        """
        Calculate optimal ignition timing for given RPM and load

        Args:
            rpm: Engine RPM
            load: Engine load (%)

        Returns:
            Timing advance in degrees BTDC
        """
        # Base timing curves for different load regions

        # IDLE (low RPM, low load)
        if rpm < 1200 and load < 20:
            timing = 12 + (rpm - 800) * 0.01
            return max(10, min(15, timing))

        # LOW LOAD (cruise/part throttle)
        elif load < 30:
            # Maximum advance for economy and smoothness
            if rpm < 2000:
                timing = 15 + (rpm - 1000) * 0.008
            elif rpm < 4000:
                timing = 25 + (rpm - 2000) * 0.003
            else:
                timing = 30 - (rpm - 4000) * 0.002
            return max(18, min(self.max_timing, timing))

        # MEDIUM LOAD (moderate acceleration)
        elif load < 70:
            if rpm < 2000:
                timing = 12 + (rpm - 1000) * 0.010
            elif rpm < 4000:
                timing = 22 + (rpm - 2000) * 0.004
            elif rpm < 6000:
                timing = 28 - (rpm - 4000) * 0.002
            else:
                # VVTL-i zone - reduce timing slightly
                timing = 25 - (rpm - 6000) * 0.003
            return max(12, min(self.max_timing - 2, timing))

        # HIGH LOAD / WOT (maximum power)
        else:
            if rpm < 2000:
                # Low RPM WOT - prevent knock
                timing = 10 + (rpm - 1000) * 0.006
            elif rpm < 4000:
                # Mid-range power
                timing = 18 + (rpm - 2000) * 0.005
            elif rpm < 6000:
                # Pre-lift power band
                timing = 26 + (rpm - 4000) * 0.002
                # Octane-dependent limit
                if self.octane < 93:
                    timing -= 3  # Conservative for 91 RON
            else:
                # VVTL-i ENGAGED - HIGH LIFT POWER MODE
                # This is where we make maximum power
                if rpm < 7000:
                    timing = 28 - (rpm - 6000) * 0.001
                else:
                    # Peak power zone (7000-8200 RPM)
                    timing = 27 - (rpm - 7000) * 0.0015

                # Octane adjustment
                if self.octane < 93:
                    timing -= 4  # More conservative for 91 RON at high RPM

            return max(10, min(self.max_timing - 4, timing))

    def apply_knock_retard(self, rpm, load, knock_count):
        """
        Apply knock retard to timing map

        Args:
            rpm: Engine RPM
            load: Engine load (%)
            knock_count: Number of knock events detected

        Returns:
            Retarded timing value
        """
        # Find map indices
        rpm_idx = np.searchsorted(self.rpm_points, rpm)
        load_idx = np.searchsorted(self.load_points, load)

        rpm_idx = min(rpm_idx, len(self.rpm_points) - 1)
        load_idx = min(load_idx, len(self.load_points) - 1)

        # Calculate retard amount
        retard = min(knock_count * 2, 10)  # Max 10 degrees retard

        # Update knock retard map
        self.knock_retard_map[rpm_idx, load_idx] = retard

        # Return final timing
        base_timing = self.timing_map[rpm_idx, load_idx]
        return base_timing - retard

    def calculate_timing_corrections(self, coolant_temp, intake_temp):
        """
        Calculate timing corrections based on temperatures

        Args:
            coolant_temp: Coolant temperature (Celsius)
            intake_temp: Intake air temperature (Celsius)

        Returns:
            Total timing correction (degrees)
        """
        correction = 0

        # Coolant temperature correction
        if coolant_temp < 60:
            # Cold engine - retard slightly
            correction -= (60 - coolant_temp) * 0.1
        elif coolant_temp > 95:
            # Hot engine - retard for safety
            correction -= (coolant_temp - 95) * 0.3

        # Intake air temperature correction
        if intake_temp > 40:
            # Hot intake air - retard to prevent knock
            correction -= (intake_temp - 40) * 0.2

        return max(-10, correction)  # Limit total correction

    def export_map_csv(self, filename='ignition_map.csv'):
        """
        Export ignition timing map to CSV file

        Args:
            filename: Output filename
        """
        import csv

        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)

            # Header row
            header = ['RPM / Load'] + [f'{load}%' for load in self.load_points]
            writer.writerow(header)

            # Data rows
            for i, rpm in enumerate(self.rpm_points):
                row = [f'{rpm} RPM'] + list(self.timing_map[i, :])
                writer.writerow(row)

        print(f"Ignition map exported to {filename}")

    def print_map(self):
        """Print ignition timing map to console"""
        print(f"\n{'='*80}")
        print(f"IGNITION TIMING MAP (degrees BTDC) - Octane: {self.octane} RON")
        print(f"{'='*80}")
        print(f"{'RPM':<8}", end='')
        for load in self.load_points:
            print(f"{load:>6}%", end='')
        print()
        print('-' * 80)

        for i, rpm in enumerate(self.rpm_points):
            print(f"{rpm:<8}", end='')
            for j in range(len(self.load_points)):
                timing = self.timing_map[i, j]
                print(f"{timing:>7.1f}", end='')
                # Highlight VVTL-i zone
                if rpm >= 6000 and self.load_points[j] >= 70:
                    print('*', end='')
                else:
                    print(' ', end='')
            print()

        print('-' * 80)
        print("* = VVTL-i High Lift Zone (Maximum Power)")
        print(f"{'='*80}\n")


class DwellTimeCalculator:
    """Calculate ignition coil dwell time"""

    def __init__(self):
        self.min_dwell = 2.0  # ms
        self.max_dwell = 6.0  # ms

    def calculate_dwell(self, rpm, battery_voltage=14.0):
        """
        Calculate optimal coil dwell time

        Args:
            rpm: Engine RPM
            battery_voltage: Battery voltage (V)

        Returns:
            Dwell time in milliseconds
        """
        # Base dwell time (voltage compensated)
        base_dwell = 3.5 * (14.0 / battery_voltage)

        # RPM compensation
        if rpm < 2000:
            dwell = base_dwell
        elif rpm < 6000:
            # Reduce slightly at mid RPM
            dwell = base_dwell - (rpm - 2000) * 0.0001
        else:
            # Minimum dwell at high RPM
            dwell = base_dwell - 0.4

        return max(self.min_dwell, min(self.max_dwell, dwell))


class KnockDetection:
    """Knock detection and protection system"""

    def __init__(self):
        self.knock_threshold = 50  # Arbitrary knock sensor value
        self.knock_count = 0
        self.knock_retard = 0
        self.retard_recovery_rate = 0.5  # degrees per second

    def process_knock_sensor(self, knock_value, rpm, load):
        """
        Process knock sensor reading and adjust timing

        Args:
            knock_value: Raw knock sensor value
            rpm: Engine RPM
            load: Engine load (%)

        Returns:
            Timing retard amount (degrees)
        """
        if knock_value > self.knock_threshold:
            # Knock detected!
            self.knock_count += 1

            # Immediate retard
            retard_amount = min(self.knock_count * 2, 10)
            self.knock_retard = retard_amount

            print(f"KNOCK DETECTED at {rpm} RPM, {load}% load - Retarding {retard_amount}°")

        else:
            # No knock - gradually recover timing
            if self.knock_retard > 0:
                self.knock_retard = max(0, self.knock_retard - self.retard_recovery_rate)

            # Reset knock count if no knock for a while
            if self.knock_count > 0:
                self.knock_count = max(0, self.knock_count - 1)

        return self.knock_retard

    def reset(self):
        """Reset knock detection system"""
        self.knock_count = 0
        self.knock_retard = 0
