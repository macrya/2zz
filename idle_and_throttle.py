"""
Idle Control and Throttle Response Optimization for Toyota 2ZZ-GE
Provides smooth idle and sharp throttle response for maximum performance
"""

from engine_specs import Engine2ZZ


class IdleControl:
    """
    Idle Air Control (IAC) system
    Maintains stable idle under all conditions
    """

    def __init__(self, target_rpm=850):
        """
        Initialize idle control system

        Args:
            target_rpm: Target idle RPM
        """
        self.target_rpm = target_rpm
        self.current_iac_position = 30  # % open (0-100)

        # PID controller gains
        self.kp = 0.5   # Proportional gain
        self.ki = 0.1   # Integral gain
        self.kd = 0.05  # Derivative gain

        # PID state
        self.integral = 0
        self.previous_error = 0

    def calculate_iac_position(self, current_rpm, coolant_temp, ac_on=False, time_delta=0.02):
        """
        Calculate optimal IAC valve position using PID control

        Args:
            current_rpm: Current engine RPM
            coolant_temp: Coolant temperature (Celsius)
            ac_on: Is A/C compressor running
            time_delta: Time since last update (seconds)

        Returns:
            IAC position (0-100%)
        """
        # Adjust target RPM based on conditions
        adjusted_target = self.get_adjusted_target(coolant_temp, ac_on)

        # Calculate error
        error = adjusted_target - current_rpm

        # PID calculations
        self.integral += error * time_delta
        derivative = (error - self.previous_error) / time_delta if time_delta > 0 else 0

        # PID output
        pid_output = (
            self.kp * error +
            self.ki * self.integral +
            self.kd * derivative
        )

        # Update IAC position
        self.current_iac_position += pid_output * 0.1

        # Clamp to valid range
        self.current_iac_position = max(0, min(100, self.current_iac_position))

        # Store error for next iteration
        self.previous_error = error

        return self.current_iac_position

    def get_adjusted_target(self, coolant_temp, ac_on):
        """
        Get target RPM adjusted for conditions

        Args:
            coolant_temp: Coolant temperature
            ac_on: A/C status

        Returns:
            Adjusted target RPM
        """
        target = self.target_rpm

        # Cold start - higher idle
        if coolant_temp < 60:
            target += (60 - coolant_temp) * 10  # +10 RPM per degree below 60°C

        # A/C compensation - increase idle when A/C is on
        if ac_on:
            target += 100  # +100 RPM for A/C load

        return min(target, 1500)  # Cap at 1500 RPM

    def reset(self):
        """Reset PID controller state"""
        self.integral = 0
        self.previous_error = 0


class ThrottleResponse:
    """
    Throttle response optimization
    Maps pedal position to actual throttle opening
    """

    def __init__(self, response_mode='sport'):
        """
        Initialize throttle response system

        Args:
            response_mode: 'eco', 'normal', 'sport', or 'track'
        """
        self.response_mode = response_mode
        self.throttle_maps = self._generate_throttle_maps()

    def _generate_throttle_maps(self):
        """
        Generate throttle response curves for different modes

        Returns:
            Dictionary of throttle maps
        """
        import numpy as np

        # Pedal positions (0-100%)
        pedal = np.array([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100])

        maps = {
            # Eco mode - gradual response, delayed power
            'eco': np.array([0, 5, 12, 20, 30, 42, 55, 68, 82, 93, 100]),

            # Normal mode - linear response
            'normal': np.array([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]),

            # Sport mode - aggressive response, early power
            'sport': np.array([0, 15, 28, 42, 55, 67, 77, 85, 92, 97, 100]),

            # Track mode - very aggressive, maximum response
            'track': np.array([0, 20, 35, 50, 65, 77, 86, 92, 96, 98, 100]),
        }

        return {mode: {'pedal': pedal, 'throttle': values}
                for mode, values in maps.items()}

    def calculate_throttle_opening(self, pedal_position):
        """
        Calculate actual throttle opening from pedal position

        Args:
            pedal_position: Accelerator pedal position (0-100%)

        Returns:
            Actual throttle opening (0-100%)
        """
        import numpy as np

        # Get current map
        current_map = self.throttle_maps[self.response_mode]

        # Interpolate throttle opening
        throttle = np.interp(
            pedal_position,
            current_map['pedal'],
            current_map['throttle']
        )

        return throttle

    def set_mode(self, mode):
        """
        Change throttle response mode

        Args:
            mode: 'eco', 'normal', 'sport', or 'track'
        """
        if mode in self.throttle_maps:
            self.response_mode = mode
            print(f"Throttle response mode set to: {mode.upper()}")
        else:
            print(f"Invalid mode: {mode}")

    def print_map(self):
        """Print current throttle response map"""
        print(f"\n{'='*60}")
        print(f"THROTTLE RESPONSE MAP - Mode: {self.response_mode.upper()}")
        print(f"{'='*60}")
        print(f"{'Pedal %':<12} {'Throttle %':<12} {'Description'}")
        print('-' * 60)

        current_map = self.throttle_maps[self.response_mode]

        descriptions = {
            0: "Closed",
            25: "Light acceleration",
            50: "Moderate acceleration",
            75: "Heavy acceleration",
            100: "Full throttle (WOT)"
        }

        for i, (pedal, throttle) in enumerate(zip(current_map['pedal'], current_map['throttle'])):
            desc = descriptions.get(int(pedal), "")
            print(f"{pedal:<12.0f} {throttle:<12.0f} {desc}")

        print(f"{'='*60}\n")


class RevMatchingAssist:
    """
    Automatic rev-matching for downshifts
    Blips throttle during downshifts for smooth engagement
    """

    def __init__(self):
        self.enabled = False
        self.active = False

    def enable(self):
        """Enable rev-matching assist"""
        self.enabled = True
        print("Rev-Matching Assist ENABLED")

    def disable(self):
        """Disable rev-matching assist"""
        self.enabled = False
        self.active = False
        print("Rev-Matching Assist DISABLED")

    def calculate_target_rpm(self, current_rpm, current_gear, target_gear, vehicle_speed):
        """
        Calculate target RPM for downshift

        Args:
            current_rpm: Current engine RPM
            current_gear: Current gear
            target_gear: Target gear after downshift
            vehicle_speed: Vehicle speed (km/h)

        Returns:
            Target RPM for rev match
        """
        if target_gear >= current_gear:
            return current_rpm  # Not a downshift

        # Simplified gear ratio calculation
        # Real implementation would use actual gear ratios
        gear_ratios = {
            1: 3.166,
            2: 1.904,
            3: 1.392,
            4: 1.031,
            5: 0.815,
            6: 0.725,  # If 6-speed
        }

        final_drive = 4.529  # 2ZZ final drive ratio

        if target_gear not in gear_ratios or current_gear not in gear_ratios:
            return current_rpm

        # Calculate target RPM based on vehicle speed and target gear
        current_ratio = gear_ratios[current_gear] * final_drive
        target_ratio = gear_ratios[target_gear] * final_drive

        target_rpm = current_rpm * (target_ratio / current_ratio)

        return min(target_rpm, Engine2ZZ.REDLINE)

    def calculate_throttle_blip(self, current_rpm, target_rpm):
        """
        Calculate throttle blip amount

        Args:
            current_rpm: Current RPM
            target_rpm: Target RPM for rev match

        Returns:
            Throttle position for blip (0-100%)
        """
        rpm_delta = target_rpm - current_rpm

        if rpm_delta <= 0:
            return 0  # No blip needed

        # Calculate proportional throttle opening
        # More RPM needed = more throttle
        throttle_blip = min(rpm_delta / 50, 70)  # Cap at 70% throttle

        return throttle_blip

    def update(self, clutch_depressed, current_rpm, current_gear,
               target_gear, vehicle_speed):
        """
        Update rev-matching system

        Args:
            clutch_depressed: Is clutch pressed
            current_rpm: Current engine RPM
            current_gear: Current gear
            target_gear: Target gear (from gear selector)
            vehicle_speed: Vehicle speed

        Returns:
            Dictionary with throttle adjustment
        """
        if not self.enabled:
            return {'throttle_adjust': 0, 'active': False}

        # Activate when clutch is depressed and downshifting
        should_activate = (
            clutch_depressed and
            target_gear < current_gear and
            target_gear > 0
        )

        if should_activate:
            self.active = True

            # Calculate target RPM
            target_rpm = self.calculate_target_rpm(
                current_rpm, current_gear, target_gear, vehicle_speed
            )

            # Calculate throttle blip
            throttle_blip = self.calculate_throttle_blip(current_rpm, target_rpm)

            return {
                'throttle_adjust': throttle_blip,
                'active': True,
                'target_rpm': target_rpm,
            }
        else:
            self.active = False
            return {'throttle_adjust': 0, 'active': False}


class LaunchControl:
    """
    Launch control system for optimal standing starts
    Limits RPM and manages clutch slip for maximum traction
    """

    def __init__(self, launch_rpm=5000):
        """
        Initialize launch control

        Args:
            launch_rpm: RPM to hold during launch
        """
        self.launch_rpm = launch_rpm
        self.enabled = False
        self.active = False

    def enable(self, launch_rpm=None):
        """
        Enable launch control

        Args:
            launch_rpm: Optional custom launch RPM
        """
        if launch_rpm:
            self.launch_rpm = min(launch_rpm, 6500)  # Safety limit

        self.enabled = True
        print(f"Launch Control ENABLED - Launch RPM: {self.launch_rpm}")

    def disable(self):
        """Disable launch control"""
        self.enabled = False
        self.active = False
        print("Launch Control DISABLED")

    def update(self, rpm, tps, vehicle_speed, brake_pressed, clutch_depressed):
        """
        Update launch control system

        Args:
            rpm: Current RPM
            tps: Throttle position
            vehicle_speed: Vehicle speed (km/h)
            brake_pressed: Is brake pedal pressed
            clutch_depressed: Is clutch pressed

        Returns:
            Dictionary with RPM limit and status
        """
        if not self.enabled:
            return {'rpm_limit': None, 'active': False}

        # Conditions for activation:
        # - Vehicle stopped or very slow
        # - Brake pressed OR clutch pressed
        # - Throttle above 50%

        should_activate = (
            vehicle_speed < 5 and
            (brake_pressed or clutch_depressed) and
            tps > 50
        )

        if should_activate:
            self.active = True

            # Limit RPM to launch RPM
            return {
                'rpm_limit': self.launch_rpm,
                'active': True,
                'ignition_cut': rpm > self.launch_rpm,
            }
        else:
            # Deactivate when moving
            if vehicle_speed > 10:
                self.active = False

            return {'rpm_limit': None, 'active': False}
