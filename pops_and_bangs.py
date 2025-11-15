"""
Pops and Bangs (Overrun/Anti-lag) System for Toyota 2ZZ-GE
Creates exhaust pops and flames on deceleration and gear changes

WARNING: This feature increases exhaust temperatures and can damage
catalytic converters and exhaust components. Use with caution.
"""

from engine_specs import Engine2ZZ


class PopsAndBangs:
    """
    Pops and Bangs controller - creates exhaust effects through
    timing retard and fuel injection during overrun
    """

    def __init__(self, intensity='medium'):
        """
        Initialize pops and bangs system

        Args:
            intensity: 'mild', 'medium', or 'aggressive'
        """
        self.intensity = intensity
        self.enabled = False
        self.active = False

        # Intensity presets
        self.presets = {
            'mild': {
                'timing_retard': 10,      # degrees
                'fuel_cut_delay': 500,    # ms before cutting fuel
                'fuel_reintroduce': 0.3,  # % of normal fuel amount
                'min_rpm': 3500,          # Minimum RPM for activation
                'min_tps_close_rate': 20, # % per second
            },
            'medium': {
                'timing_retard': 20,
                'fuel_cut_delay': 300,
                'fuel_reintroduce': 0.5,
                'min_rpm': 3000,
                'min_tps_close_rate': 30,
            },
            'aggressive': {
                'timing_retard': 30,
                'fuel_cut_delay': 200,
                'fuel_reintroduce': 0.7,
                'min_rpm': 2500,
                'min_tps_close_rate': 40,
            }
        }

        self.settings = self.presets.get(intensity, self.presets['medium'])

    def enable(self):
        """Enable pops and bangs system"""
        self.enabled = True
        print(f"Pops and Bangs ENABLED - Intensity: {self.intensity}")
        print("WARNING: Monitor exhaust temps and catalytic converter health!")

    def disable(self):
        """Disable pops and bangs system"""
        self.enabled = False
        self.active = False
        print("Pops and Bangs DISABLED")

    def should_activate(self, rpm, tps, tps_rate, gear):
        """
        Determine if pops and bangs should activate

        Args:
            rpm: Current engine RPM
            tps: Current throttle position (%)
            tps_rate: Rate of throttle change (% per second)
            gear: Current gear (0 = neutral)

        Returns:
            Boolean indicating if system should activate
        """
        if not self.enabled:
            return False

        # Conditions for activation:
        # 1. RPM above minimum threshold
        # 2. Throttle closing rapidly (overrun/decel)
        # 3. In gear (not neutral)

        rpm_ok = rpm >= self.settings['min_rpm']
        throttle_closing = tps < 5 and tps_rate < -self.settings['min_tps_close_rate']
        in_gear = gear > 0

        return rpm_ok and throttle_closing and in_gear

    def calculate_timing_adjustment(self, rpm):
        """
        Calculate timing retard for pops and bangs

        Args:
            rpm: Current engine RPM

        Returns:
            Timing retard in degrees (negative value)
        """
        if not self.active:
            return 0

        # More retard at higher RPM for more dramatic effect
        base_retard = self.settings['timing_retard']

        if rpm > 6000:
            # VVTL-i zone - maximum effect
            retard = base_retard + 5
        elif rpm > 4000:
            retard = base_retard
        else:
            retard = base_retard - 5

        return -abs(retard)  # Return negative (retard)

    def calculate_fuel_amount(self, time_since_decel):
        """
        Calculate fuel amount during overrun

        Args:
            time_since_decel: Time since deceleration started (ms)

        Returns:
            Fuel multiplier (0.0 to 1.0)
        """
        if not self.active:
            return 1.0

        delay = self.settings['fuel_cut_delay']
        reintroduce = self.settings['fuel_reintroduce']

        if time_since_decel < delay:
            # Normal fuel cut phase
            return 0.0
        else:
            # Reintroduce fuel for pops
            # Pulse fuel on and off for crackling effect
            pulse_cycle = 100  # ms
            phase = (time_since_decel - delay) % pulse_cycle

            if phase < pulse_cycle * 0.4:
                return reintroduce  # Fuel on
            else:
                return 0.0  # Fuel off

    def update(self, rpm, tps, tps_rate, gear, time_delta):
        """
        Update pops and bangs system state

        Args:
            rpm: Current engine RPM
            tps: Current throttle position (%)
            tps_rate: Rate of throttle change
            gear: Current gear
            time_delta: Time since last update (ms)

        Returns:
            Dictionary with timing and fuel adjustments
        """
        # Check if should activate
        should_activate = self.should_activate(rpm, tps, tps_rate, gear)

        if should_activate and not self.active:
            self.active = True
            self.decel_time = 0
            print(f"POPS AND BANGS ACTIVATED at {rpm} RPM")

        elif not should_activate and self.active:
            self.active = False
            print("Pops and Bangs deactivated")

        # Update timing
        if self.active:
            self.decel_time += time_delta

        # Calculate adjustments
        return {
            'active': self.active,
            'timing_adjust': self.calculate_timing_adjustment(rpm),
            'fuel_multiplier': self.calculate_fuel_amount(self.decel_time if self.active else 0),
            'exhaust_temp_warning': self.active,  # Warn about high temps
        }

    def get_status(self):
        """Get current system status"""
        return {
            'enabled': self.enabled,
            'active': self.active,
            'intensity': self.intensity,
            'settings': self.settings,
        }


class AntiLag:
    """
    Anti-lag system for turbocharged applications
    Maintains boost pressure during gear changes

    Note: 2ZZ is naturally aspirated stock, but can be turbocharged
    """

    def __init__(self):
        self.enabled = False
        self.active = False

    def enable(self):
        """Enable anti-lag system"""
        self.enabled = True
        print("Anti-Lag System ENABLED")
        print("WARNING: Only for turbocharged engines!")
        print("WARNING: Extremely high exhaust temperatures!")

    def disable(self):
        """Disable anti-lag system"""
        self.enabled = False
        self.active = False
        print("Anti-Lag System DISABLED")

    def should_activate(self, rpm, tps, boost_pressure, clutch_depressed):
        """
        Determine if anti-lag should activate

        Args:
            rpm: Engine RPM
            tps: Throttle position (%)
            boost_pressure: Current boost pressure (bar)
            clutch_depressed: Boolean, is clutch pressed

        Returns:
            Boolean indicating activation
        """
        if not self.enabled:
            return False

        # Activate during gear changes (clutch in, high RPM, throttle open)
        return (
            clutch_depressed and
            rpm > 3000 and
            tps > 50 and
            boost_pressure > 0.2  # Some boost present
        )

    def calculate_adjustments(self, rpm):
        """
        Calculate anti-lag timing and fuel adjustments

        Args:
            rpm: Engine RPM

        Returns:
            Dictionary with adjustments
        """
        if not self.active:
            return {
                'timing_adjust': 0,
                'fuel_multiplier': 1.0,
                'ignition_cut_pattern': None,
            }

        # Extreme timing retard
        timing_retard = -40  # degrees ATDC (yes, after TDC!)

        # Increased fuel
        fuel_mult = 1.5

        # Ignition cut pattern (alternate cylinders)
        # This helps keep turbine spinning
        cut_pattern = [1, 0, 1, 0]  # Cut cylinders 2 and 4

        return {
            'timing_adjust': timing_retard,
            'fuel_multiplier': fuel_mult,
            'ignition_cut_pattern': cut_pattern,
            'exhaust_temp_critical': True,
        }

    def update(self, rpm, tps, boost_pressure, clutch_depressed):
        """
        Update anti-lag system state

        Args:
            rpm: Engine RPM
            tps: Throttle position
            boost_pressure: Boost pressure
            clutch_depressed: Clutch state

        Returns:
            Dictionary with adjustments
        """
        should_activate = self.should_activate(rpm, tps, boost_pressure, clutch_depressed)

        if should_activate and not self.active:
            self.active = True
            print(f"ANTI-LAG ACTIVATED at {rpm} RPM")

        elif not should_activate and self.active:
            self.active = False
            print("Anti-Lag deactivated")

        return self.calculate_adjustments(rpm)


class ExhaustStrategy:
    """
    Combined exhaust sound strategy controller
    Manages pops and bangs, anti-lag, and other exhaust effects
    """

    def __init__(self):
        self.pops_and_bangs = PopsAndBangs(intensity='medium')
        self.anti_lag = AntiLag()

        # Safety limits
        self.max_exhaust_temp = 900  # Celsius
        self.max_cat_temp = 800  # Celsius (catalytic converter)

    def enable_pops_and_bangs(self, intensity='medium'):
        """Enable pops and bangs with specified intensity"""
        self.pops_and_bangs = PopsAndBangs(intensity=intensity)
        self.pops_and_bangs.enable()

    def disable_pops_and_bangs(self):
        """Disable pops and bangs"""
        self.pops_and_bangs.disable()

    def enable_anti_lag(self):
        """Enable anti-lag system"""
        self.anti_lag.enable()

    def disable_anti_lag(self):
        """Disable anti-lag system"""
        self.anti_lag.disable()

    def update(self, engine_state):
        """
        Update all exhaust strategies

        Args:
            engine_state: Dictionary with current engine parameters

        Returns:
            Combined adjustments from all active strategies
        """
        # Get pops and bangs adjustments
        pops_adj = self.pops_and_bangs.update(
            engine_state['rpm'],
            engine_state['tps'],
            engine_state['tps_rate'],
            engine_state['gear'],
            engine_state['time_delta']
        )

        # Get anti-lag adjustments
        antilag_adj = self.anti_lag.update(
            engine_state['rpm'],
            engine_state['tps'],
            engine_state.get('boost_pressure', 0),
            engine_state.get('clutch_depressed', False)
        )

        # Combine adjustments (anti-lag takes priority)
        if self.anti_lag.active:
            combined = antilag_adj
        else:
            combined = pops_adj

        # Safety check for exhaust temperature
        if engine_state.get('exhaust_temp', 0) > self.max_exhaust_temp:
            print(f"WARNING: Exhaust temp too high! Disabling effects.")
            combined['timing_adjust'] = 0
            combined['fuel_multiplier'] = 1.0

        return combined

    def get_status(self):
        """Get status of all exhaust strategies"""
        return {
            'pops_and_bangs': self.pops_and_bangs.get_status(),
            'anti_lag': {
                'enabled': self.anti_lag.enabled,
                'active': self.anti_lag.active,
            }
        }
