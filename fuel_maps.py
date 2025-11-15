"""
Fuel Mapping System for Toyota 2ZZ-GE
Optimized for Kenyan fuels (91-93 RON) and maximum power output
"""

import numpy as np
from engine_specs import Engine2ZZ, FuelSpecs, TuningLimits


class FuelMap:
    """Fuel map generator and manager for 2ZZ engine"""

    def __init__(self, octane_rating=93):
        """
        Initialize fuel map for specific octane rating

        Args:
            octane_rating: Fuel octane (RON) - 91 or 93 for Kenya
        """
        self.octane = octane_rating
        self.rpm_points = Engine2ZZ.get_rpm_breakpoints()
        self.load_points = Engine2ZZ.get_load_breakpoints()
        self.tps_points = Engine2ZZ.get_tps_breakpoints()

        # Initialize maps
        self.afr_map = self._generate_afr_map()
        self.lambda_map = self._generate_lambda_map()
        self.fuel_correction_map = self._generate_fuel_correction_map()

    def _generate_afr_map(self):
        """
        Generate Air-Fuel Ratio map optimized for power

        Returns:
            2D numpy array [RPM x Load] of AFR values
        """
        rpm_count = len(self.rpm_points)
        load_count = len(self.load_points)

        afr_map = np.zeros((rpm_count, load_count))

        for i, rpm in enumerate(self.rpm_points):
            for j, load in enumerate(self.load_points):
                afr_map[i, j] = self._calculate_optimal_afr(rpm, load)

        return afr_map

    def _calculate_optimal_afr(self, rpm, load):
        """
        Calculate optimal AFR for given RPM and load

        Args:
            rpm: Engine RPM
            load: Engine load (%)

        Returns:
            Optimal AFR value
        """
        # Idle conditions
        if rpm < 1200 and load < 20:
            return FuelSpecs.AFR_TARGETS['idle']

        # Light cruise
        elif load < 30:
            return FuelSpecs.AFR_TARGETS['cruise']

        # Part throttle
        elif load < 70:
            return FuelSpecs.AFR_TARGETS['part_throttle']

        # Full throttle - POWER MODE
        elif load >= 70:
            # High RPM needs richer mixture for cooling and power
            if rpm >= 6000:
                # VVTL-i lift zone - richest for maximum power
                return FuelSpecs.AFR_TARGETS['wot_high_rpm']
            elif rpm >= 4000:
                return FuelSpecs.AFR_TARGETS['full_throttle']
            else:
                # Low RPM full throttle
                return 13.0

        return FuelSpecs.AFR_TARGETS['part_throttle']

    def _generate_lambda_map(self):
        """
        Generate Lambda map from AFR map

        Returns:
            2D numpy array [RPM x Load] of Lambda values
        """
        return self.afr_map / Engine2ZZ.STOICH_AFR

    def _generate_fuel_correction_map(self):
        """
        Generate fuel correction factors for different conditions

        Returns:
            Dictionary of correction maps
        """
        corrections = {
            'coolant_temp': self._generate_coolant_correction(),
            'intake_temp': self._generate_intake_correction(),
            'altitude': self._generate_altitude_correction(),
        }
        return corrections

    def _generate_coolant_correction(self):
        """
        Coolant temperature enrichment correction

        Returns:
            Dictionary mapping temperature to correction factor
        """
        # Temperature in Celsius : Correction multiplier
        return {
            -20: 1.50,  # Very cold - rich mixture
            -10: 1.35,
            0: 1.20,
            10: 1.15,
            20: 1.10,
            30: 1.08,
            40: 1.05,
            50: 1.03,
            60: 1.02,
            70: 1.01,
            80: 1.00,  # Normal operating temp
            90: 1.00,
            95: 1.02,  # Slight enrichment when hot
            100: 1.05,
            105: 1.08,  # Protection enrichment
        }

    def _generate_intake_correction(self):
        """
        Intake air temperature correction

        Returns:
            Dictionary mapping temperature to correction factor
        """
        # Temperature in Celsius : Correction multiplier
        return {
            0: 0.95,   # Cold air - lean slightly
            10: 0.97,
            20: 0.98,
            25: 1.00,  # Reference temp
            30: 1.01,
            40: 1.03,
            50: 1.05,  # Hot air - enrich slightly
            60: 1.08,
        }

    def _generate_altitude_correction(self):
        """
        Altitude/atmospheric pressure correction for Kenya
        Nairobi is at ~1,795m elevation

        Returns:
            Dictionary mapping altitude to correction factor
        """
        # Altitude in meters : Correction multiplier
        return {
            0: 1.00,     # Sea level (Mombasa)
            500: 0.98,
            1000: 0.96,
            1500: 0.94,
            1795: 0.92,  # Nairobi
            2000: 0.91,
            2500: 0.88,
        }

    def get_afr_at_point(self, rpm, load):
        """
        Get AFR value at specific RPM and load

        Args:
            rpm: Engine RPM
            load: Engine load (%)

        Returns:
            AFR value (interpolated)
        """
        # Find nearest indices
        rpm_idx = np.searchsorted(self.rpm_points, rpm)
        load_idx = np.searchsorted(self.load_points, load)

        # Boundary check
        rpm_idx = min(rpm_idx, len(self.rpm_points) - 1)
        load_idx = min(load_idx, len(self.load_points) - 1)

        return self.afr_map[rpm_idx, load_idx]

    def export_map_csv(self, filename='fuel_map.csv'):
        """
        Export fuel map to CSV file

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
                row = [f'{rpm} RPM'] + list(self.afr_map[i, :])
                writer.writerow(row)

        print(f"Fuel map exported to {filename}")

    def print_map(self):
        """Print fuel map to console"""
        print(f"\n{'='*80}")
        print(f"FUEL MAP - AFR Table (Octane: {self.octane} RON)")
        print(f"{'='*80}")
        print(f"{'RPM':<8}", end='')
        for load in self.load_points:
            print(f"{load:>6}%", end='')
        print()
        print('-' * 80)

        for i, rpm in enumerate(self.rpm_points):
            print(f"{rpm:<8}", end='')
            for j in range(len(self.load_points)):
                print(f"{self.afr_map[i, j]:>7.2f}", end='')
            print()

        print(f"{'='*80}\n")


class InjectorCalculator:
    """Calculate injector pulse width and duty cycle"""

    def __init__(self, injector_size=310):
        """
        Initialize injector calculator

        Args:
            injector_size: Injector flow rate in cc/min
        """
        self.injector_size = injector_size
        self.fuel_pressure = Engine2ZZ.FUEL_PRESSURE

    def calculate_pulse_width(self, rpm, load, afr_target):
        """
        Calculate required injector pulse width

        Args:
            rpm: Engine RPM
            load: Engine load (%)
            afr_target: Target AFR

        Returns:
            Pulse width in milliseconds
        """
        # Simplified calculation
        # Real ECU would use MAF/MAP sensor data

        # Estimate air mass
        ve = load / 100  # Volumetric efficiency approximation
        air_mass = (Engine2ZZ.DISPLACEMENT * ve * rpm / 2) / 60

        # Fuel mass required
        fuel_mass = air_mass / afr_target

        # Convert to injector pulse width
        # This is simplified; real calculation involves injector flow, pressure, etc.
        pulse_width = (fuel_mass * 1000) / (self.injector_size * (rpm / 120))

        return max(0.5, min(20, pulse_width))  # Limit to realistic range

    def calculate_duty_cycle(self, pulse_width, rpm):
        """
        Calculate injector duty cycle

        Args:
            pulse_width: Pulse width in ms
            rpm: Engine RPM

        Returns:
            Duty cycle as percentage
        """
        # Time available per injection cycle (4-stroke)
        cycle_time = (60 / rpm) * 1000 / 2  # ms per injection opportunity

        duty_cycle = (pulse_width / cycle_time) * 100

        return min(100, duty_cycle)  # Cap at 100%


class FuelTrimCalculator:
    """Calculate short-term and long-term fuel trim adjustments"""

    def __init__(self):
        self.stft = 0  # Short-term fuel trim (%)
        self.ltft = 0  # Long-term fuel trim (%)

    def calculate_trim(self, target_afr, actual_afr):
        """
        Calculate fuel trim based on AFR error

        Args:
            target_afr: Target AFR
            actual_afr: Actual measured AFR

        Returns:
            Tuple of (STFT, LTFT) in percent
        """
        # AFR error
        error = ((actual_afr - target_afr) / target_afr) * 100

        # Short-term trim responds quickly
        self.stft = -error * 0.5  # Proportional response

        # Long-term trim integrates over time
        self.ltft += -error * 0.01  # Slow integration

        # Limit trims to ±25%
        self.stft = max(-25, min(25, self.stft))
        self.ltft = max(-25, min(25, self.ltft))

        return self.stft, self.ltft
