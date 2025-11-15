"""
Toyota 2ZZ-GE Engine Specifications and Base Tuning Parameters
Optimized for Kenyan fuel (91-93 RON) and maximum power output
"""

class Engine2ZZ:
    """Toyota 2ZZ-GE Engine Specifications"""

    # Engine specifications
    DISPLACEMENT = 1.8  # Liters
    CYLINDERS = 4
    BORE = 82.0  # mm
    STROKE = 85.0  # mm
    COMPRESSION_RATIO = 11.5  # Stock ratio
    MAX_RPM = 8200  # With VVTL-i (lift engagement at 6000 RPM)
    LIFT_ENGAGEMENT_RPM = 6000  # VVTL-i lift point
    REDLINE = 8200
    IDLE_RPM = 850

    # Valve timing
    INTAKE_VALVE_OPEN = -10  # BTDC
    INTAKE_VALVE_CLOSE = 50  # ABDC
    EXHAUST_VALVE_OPEN = -50  # BBDC
    EXHAUST_VALVE_CLOSE = 10  # ATDC

    # Fuel system
    INJECTOR_SIZE = 310  # cc/min (stock)
    FUEL_PRESSURE = 3.5  # bar

    # Kenyan fuel specifications
    KENYA_OCTANE_MIN = 91  # RON (Regular)
    KENYA_OCTANE_MAX = 93  # RON (Premium)
    RECOMMENDED_OCTANE = 93  # For maximum power

    # Stoichiometric ratio
    STOICH_AFR = 14.7  # Air-Fuel Ratio for gasoline

    # Performance tuning targets
    TARGET_POWER_RPM = 7600  # RPM for peak power
    TARGET_TORQUE_RPM = 5200  # RPM for peak torque (before lift)

    # Temperature limits
    MAX_COOLANT_TEMP = 95  # Celsius
    MAX_INTAKE_TEMP = 50  # Celsius
    MAX_EXHAUST_TEMP = 900  # Celsius

    # Load parameters
    MIN_LOAD = 0  # %
    MAX_LOAD = 100  # %

    # Throttle parameters
    THROTTLE_MIN = 0  # %
    THROTTLE_MAX = 100  # %

    # MAP sensor range (if used)
    MAP_MIN = 20  # kPa (vacuum)
    MAP_MAX = 250  # kPa (boost, if turbocharged)

    # RPM ranges for mapping
    RPM_IDLE = 850
    RPM_LOW = 2000
    RPM_MID = 4000
    RPM_HIGH = 6000
    RPM_LIFT = 6000  # VVTL-i engagement
    RPM_PEAK = 7600
    RPM_MAX = 8200

    @staticmethod
    def get_rpm_breakpoints():
        """Return RPM breakpoints for tuning maps"""
        return [
            800, 1000, 1500, 2000, 2500, 3000, 3500, 4000,
            4500, 5000, 5500, 6000, 6500, 7000, 7500, 8000, 8200
        ]

    @staticmethod
    def get_load_breakpoints():
        """Return load breakpoints for tuning maps"""
        return [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

    @staticmethod
    def get_tps_breakpoints():
        """Return TPS (Throttle Position Sensor) breakpoints"""
        return [0, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]


class FuelSpecs:
    """Kenyan fuel specifications and tuning recommendations"""

    # Kenyan fuel grades (RON - Research Octane Number)
    FUEL_GRADES = {
        'regular': {
            'octane': 91,
            'name': 'Regular Unleaded',
            'max_timing_advance': 28,  # degrees BTDC at peak
            'max_boost': 0,  # naturally aspirated
        },
        'premium': {
            'octane': 93,
            'name': 'Premium Unleaded',
            'max_timing_advance': 32,  # degrees BTDC at peak
            'max_boost': 0.3,  # bar (light boost if turbocharged)
        }
    }

    # AFR targets for different conditions
    AFR_TARGETS = {
        'idle': 14.7,  # Stoichiometric for emissions
        'cruise': 15.5,  # Lean cruise for economy
        'part_throttle': 14.7,  # Stoich
        'full_throttle': 12.5,  # Rich for power and cooling
        'wot_high_rpm': 12.0,  # Very rich at high RPM for safety
        'decel': 18.0,  # Lean on deceleration (fuel cut territory)
    }

    # Lambda targets (1.0 = stoichiometric)
    LAMBDA_TARGETS = {
        'idle': 1.00,
        'cruise': 1.05,
        'part_throttle': 1.00,
        'full_throttle': 0.85,  # Rich for power
        'wot_high_rpm': 0.82,
    }


class TuningLimits:
    """Safety limits for tuning parameters"""

    # Ignition timing limits (degrees BTDC)
    MIN_TIMING = -10  # Maximum retard
    MAX_TIMING = 38  # Maximum advance (at low load only)

    # AFR limits
    MIN_AFR = 10.5  # Too rich = washing cylinders
    MAX_AFR = 18.0  # Too lean = detonation risk

    # Fuel pressure limits
    MIN_FUEL_PRESSURE = 2.8  # bar
    MAX_FUEL_PRESSURE = 4.5  # bar

    # Rev limiter
    SOFT_LIMITER = 8200  # Start cutting ignition
    HARD_LIMITER = 8500  # Full cut

    # Temperature limits for safety
    COOLANT_WARNING = 95  # Celsius
    COOLANT_CRITICAL = 105  # Celsius
    INTAKE_WARNING = 45  # Celsius
    INTAKE_CRITICAL = 60  # Celsius
