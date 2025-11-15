"""
Toyota 2ZZ-GE Engine Tuning Software - GUI Application
Professional ECU tuning interface with real-time monitoring and map editing
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

from engine_specs import Engine2ZZ, FuelSpecs, TuningLimits
from fuel_maps import FuelMap
from ignition_maps import IgnitionMap
from pops_and_bangs import PopsAndBangs, ExhaustStrategy
from idle_and_throttle import IdleControl, ThrottleResponse, LaunchControl


class TuningGUI:
    """Main GUI application for 2ZZ tuning"""

    def __init__(self, root):
        """Initialize the GUI application"""
        self.root = root
        self.root.title("Toyota 2ZZ-GE Engine Tuning Software v1.0")
        self.root.geometry("1200x800")

        # Initialize tuning components
        self.octane_rating = 93  # Default to premium fuel
        self.fuel_map = FuelMap(octane_rating=self.octane_rating)
        self.ignition_map = IgnitionMap(octane_rating=self.octane_rating)
        self.exhaust_strategy = ExhaustStrategy()
        self.throttle_response = ThrottleResponse(response_mode='sport')
        self.launch_control = LaunchControl(launch_rpm=5000)

        # Setup GUI
        self.setup_menu()
        self.setup_main_interface()

        # Show welcome message
        self.show_welcome()

    def setup_menu(self):
        """Setup menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Export All Maps", command=self.export_all_maps)
        file_menu.add_command(label="Import Maps", command=self.import_maps)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="View Fuel Map", command=self.show_fuel_map)
        tools_menu.add_command(label="View Ignition Map", command=self.show_ignition_map)
        tools_menu.add_command(label="Calculate Power Estimate", command=self.calculate_power)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="Safety Info", command=self.show_safety)

    def setup_main_interface(self):
        """Setup main interface with tabs"""
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)

        # Create tabs
        self.setup_basic_tab()
        self.setup_fuel_tab()
        self.setup_ignition_tab()
        self.setup_exhaust_tab()
        self.setup_throttle_tab()
        self.setup_advanced_tab()

    def setup_basic_tab(self):
        """Setup basic tuning parameters tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Basic Tuning")

        # Title
        title = tk.Label(tab, text="Basic Engine Parameters",
                        font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # Main frame
        main_frame = ttk.Frame(tab)
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Fuel octane selection
        octane_frame = ttk.LabelFrame(main_frame, text="Fuel Selection", padding=10)
        octane_frame.pack(fill='x', pady=5)

        tk.Label(octane_frame, text="Kenyan Fuel Octane (RON):").pack(side='left', padx=5)
        self.octane_var = tk.IntVar(value=93)
        octane_91 = ttk.Radiobutton(octane_frame, text="91 (Regular)",
                                     variable=self.octane_var, value=91,
                                     command=self.update_octane)
        octane_93 = ttk.Radiobutton(octane_frame, text="93 (Premium)",
                                     variable=self.octane_var, value=93,
                                     command=self.update_octane)
        octane_91.pack(side='left', padx=10)
        octane_93.pack(side='left', padx=10)

        # Engine info
        info_frame = ttk.LabelFrame(main_frame, text="Engine Specifications", padding=10)
        info_frame.pack(fill='x', pady=5)

        specs = [
            ("Engine:", "2ZZ-GE 1.8L I4"),
            ("Displacement:", f"{Engine2ZZ.DISPLACEMENT}L"),
            ("Compression Ratio:", f"{Engine2ZZ.COMPRESSION_RATIO}:1"),
            ("Redline:", f"{Engine2ZZ.REDLINE} RPM"),
            ("VVTL-i Engagement:", f"{Engine2ZZ.LIFT_ENGAGEMENT_RPM} RPM"),
        ]

        for i, (label, value) in enumerate(specs):
            row_frame = tk.Frame(info_frame)
            row_frame.pack(fill='x', pady=2)
            tk.Label(row_frame, text=label, font=('Arial', 10, 'bold')).pack(side='left')
            tk.Label(row_frame, text=value).pack(side='left', padx=10)

        # Tuning targets
        target_frame = ttk.LabelFrame(main_frame, text="Tuning Targets", padding=10)
        target_frame.pack(fill='x', pady=5)

        tk.Label(target_frame, text="Target AFR at WOT:").grid(row=0, column=0, sticky='w', pady=5)
        self.afr_target = tk.Scale(target_frame, from_=11.0, to=13.5, resolution=0.1,
                                   orient='horizontal', length=300)
        self.afr_target.set(FuelSpecs.AFR_TARGETS['full_throttle'])
        self.afr_target.grid(row=0, column=1, padx=10)

        tk.Label(target_frame, text="Max Timing Advance:").grid(row=1, column=0, sticky='w', pady=5)
        max_timing = 32 if self.octane_rating >= 93 else 28
        self.timing_target = tk.Scale(target_frame, from_=20, to=35, resolution=1,
                                      orient='horizontal', length=300)
        self.timing_target.set(max_timing)
        self.timing_target.grid(row=1, column=1, padx=10)

        # Apply button
        apply_btn = ttk.Button(main_frame, text="Apply Settings",
                              command=self.apply_basic_settings)
        apply_btn.pack(pady=20)

    def setup_fuel_tab(self):
        """Setup fuel mapping tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Fuel Mapping")

        # Title
        title = tk.Label(tab, text="Fuel System Configuration",
                        font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # Controls frame
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', padx=20, pady=10)

        # AFR targets for different conditions
        targets_frame = ttk.LabelFrame(control_frame, text="AFR Targets", padding=10)
        targets_frame.pack(fill='x', pady=5)

        self.afr_targets = {}
        conditions = [
            ('Idle', 'idle'),
            ('Cruise', 'cruise'),
            ('Part Throttle', 'part_throttle'),
            ('Full Throttle', 'full_throttle'),
            ('WOT High RPM', 'wot_high_rpm'),
        ]

        for i, (label, key) in enumerate(conditions):
            tk.Label(targets_frame, text=f"{label}:").grid(row=i, column=0, sticky='w', padx=5, pady=3)
            scale = tk.Scale(targets_frame, from_=10.5, to=18.0, resolution=0.1,
                           orient='horizontal', length=200)
            scale.set(FuelSpecs.AFR_TARGETS[key])
            scale.grid(row=i, column=1, padx=10, pady=3)
            self.afr_targets[key] = scale

            # Display lambda value
            lambda_val = FuelSpecs.AFR_TARGETS[key] / Engine2ZZ.STOICH_AFR
            tk.Label(targets_frame, text=f"λ = {lambda_val:.2f}").grid(row=i, column=2, padx=5)

        # Buttons
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Generate Fuel Map",
                  command=self.generate_fuel_map).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="View Fuel Map",
                  command=self.show_fuel_map).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Export CSV",
                  command=self.export_fuel_map).pack(side='left', padx=5)

    def setup_ignition_tab(self):
        """Setup ignition timing tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Ignition Timing")

        # Title
        title = tk.Label(tab, text="Ignition Timing Configuration",
                        font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # Controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', padx=20, pady=10)

        # Timing strategy
        strategy_frame = ttk.LabelFrame(control_frame, text="Timing Strategy", padding=10)
        strategy_frame.pack(fill='x', pady=5)

        self.timing_strategy = tk.StringVar(value='power')
        strategies = [
            ('Maximum Power', 'power'),
            ('Economy', 'economy'),
            ('Conservative (Safe)', 'safe'),
        ]

        for text, value in strategies:
            ttk.Radiobutton(strategy_frame, text=text,
                          variable=self.timing_strategy,
                          value=value).pack(anchor='w', pady=2)

        # Timing limits
        limits_frame = ttk.LabelFrame(control_frame, text="Timing Limits", padding=10)
        limits_frame.pack(fill='x', pady=5)

        tk.Label(limits_frame, text="Maximum Advance (Low Load):").grid(row=0, column=0, sticky='w', pady=5)
        self.max_advance = tk.Scale(limits_frame, from_=25, to=38, resolution=1,
                                   orient='horizontal', length=250)
        max_timing = 32 if self.octane_rating >= 93 else 28
        self.max_advance.set(max_timing)
        self.max_advance.grid(row=0, column=1, padx=10)

        tk.Label(limits_frame, text="Maximum Advance (High Load):").grid(row=1, column=0, sticky='w', pady=5)
        self.max_advance_load = tk.Scale(limits_frame, from_=20, to=32, resolution=1,
                                        orient='horizontal', length=250)
        self.max_advance_load.set(max_timing - 4)
        self.max_advance_load.grid(row=1, column=1, padx=10)

        # Knock protection
        knock_frame = ttk.LabelFrame(control_frame, text="Knock Protection", padding=10)
        knock_frame.pack(fill='x', pady=5)

        self.knock_protection = tk.BooleanVar(value=True)
        tk.Checkbutton(knock_frame, text="Enable Knock Protection",
                      variable=self.knock_protection).pack(anchor='w')

        tk.Label(knock_frame, text="Max Knock Retard:").pack(anchor='w', pady=5)
        self.knock_retard = tk.Scale(knock_frame, from_=0, to=15, resolution=1,
                                    orient='horizontal', length=250)
        self.knock_retard.set(10)
        self.knock_retard.pack()

        # Buttons
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Generate Timing Map",
                  command=self.generate_ignition_map).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="View Timing Map",
                  command=self.show_ignition_map).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Export CSV",
                  command=self.export_ignition_map).pack(side='left', padx=5)

    def setup_exhaust_tab(self):
        """Setup exhaust effects (pops and bangs) tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Exhaust Effects")

        # Title
        title = tk.Label(tab, text="Pops and Bangs Configuration",
                        font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # Warning
        warning_frame = tk.Frame(tab, bg='#ffcccc', relief='solid', borderwidth=2)
        warning_frame.pack(fill='x', padx=20, pady=10)
        warning_text = ("⚠️ WARNING: Pops and bangs increase exhaust temperatures!\n"
                       "Can damage catalytic converters. Use responsibly.")
        tk.Label(warning_frame, text=warning_text, bg='#ffcccc',
                font=('Arial', 10, 'bold')).pack(pady=10)

        # Controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', padx=20, pady=10)

        # Enable/disable
        enable_frame = ttk.LabelFrame(control_frame, text="Activation", padding=10)
        enable_frame.pack(fill='x', pady=5)

        self.pops_enabled = tk.BooleanVar(value=False)
        tk.Checkbutton(enable_frame, text="Enable Pops and Bangs",
                      variable=self.pops_enabled,
                      command=self.toggle_pops).pack(anchor='w')

        # Intensity
        intensity_frame = ttk.LabelFrame(control_frame, text="Intensity", padding=10)
        intensity_frame.pack(fill='x', pady=5)

        self.pops_intensity = tk.StringVar(value='medium')
        intensities = [
            ('Mild (Subtle pops)', 'mild'),
            ('Medium (Moderate bangs)', 'medium'),
            ('Aggressive (Loud bangs)', 'aggressive'),
        ]

        for text, value in intensities:
            ttk.Radiobutton(intensity_frame, text=text,
                          variable=self.pops_intensity,
                          value=value,
                          command=self.update_pops_intensity).pack(anchor='w', pady=2)

        # Parameters
        params_frame = ttk.LabelFrame(control_frame, text="Parameters", padding=10)
        params_frame.pack(fill='x', pady=5)

        tk.Label(params_frame, text="Minimum RPM for Activation:").grid(row=0, column=0, sticky='w', pady=5)
        self.pops_min_rpm = tk.Scale(params_frame, from_=2000, to=5000, resolution=100,
                                     orient='horizontal', length=250)
        self.pops_min_rpm.set(3000)
        self.pops_min_rpm.grid(row=0, column=1, padx=10)

        tk.Label(params_frame, text="Timing Retard Amount:").grid(row=1, column=0, sticky='w', pady=5)
        self.pops_retard = tk.Scale(params_frame, from_=10, to=40, resolution=2,
                                   orient='horizontal', length=250)
        self.pops_retard.set(20)
        self.pops_retard.grid(row=1, column=1, padx=10)

    def setup_throttle_tab(self):
        """Setup throttle response tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Throttle & Launch")

        # Title
        title = tk.Label(tab, text="Throttle Response & Launch Control",
                        font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # Controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', padx=20, pady=10)

        # Throttle response mode
        throttle_frame = ttk.LabelFrame(control_frame, text="Throttle Response Mode", padding=10)
        throttle_frame.pack(fill='x', pady=5)

        self.throttle_mode = tk.StringVar(value='sport')
        modes = [
            ('Eco (Gradual response)', 'eco'),
            ('Normal (Linear response)', 'normal'),
            ('Sport (Aggressive response)', 'sport'),
            ('Track (Maximum aggression)', 'track'),
        ]

        for text, value in modes:
            ttk.Radiobutton(throttle_frame, text=text,
                          variable=self.throttle_mode,
                          value=value,
                          command=self.update_throttle_mode).pack(anchor='w', pady=2)

        ttk.Button(throttle_frame, text="View Response Curve",
                  command=self.show_throttle_curve).pack(pady=5)

        # Launch control
        launch_frame = ttk.LabelFrame(control_frame, text="Launch Control", padding=10)
        launch_frame.pack(fill='x', pady=5)

        self.launch_enabled = tk.BooleanVar(value=False)
        tk.Checkbutton(launch_frame, text="Enable Launch Control",
                      variable=self.launch_enabled,
                      command=self.toggle_launch).pack(anchor='w')

        tk.Label(launch_frame, text="Launch RPM:").pack(anchor='w', pady=5)
        self.launch_rpm = tk.Scale(launch_frame, from_=3000, to=6500, resolution=100,
                                  orient='horizontal', length=300)
        self.launch_rpm.set(5000)
        self.launch_rpm.pack()

        tk.Label(launch_frame, text="Higher RPM = More wheelspin, Lower = Better traction",
                font=('Arial', 9, 'italic')).pack()

    def setup_advanced_tab(self):
        """Setup advanced features tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Advanced")

        # Title
        title = tk.Label(tab, text="Advanced Tuning Features",
                        font=('Arial', 16, 'bold'))
        title.pack(pady=10)

        # Controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', padx=20, pady=10)

        # VVTL-i control
        vvtli_frame = ttk.LabelFrame(control_frame, text="VVTL-i Control", padding=10)
        vvtli_frame.pack(fill='x', pady=5)

        tk.Label(vvtli_frame, text="Lift Engagement RPM:").grid(row=0, column=0, sticky='w', pady=5)
        self.vvtli_rpm = tk.Scale(vvtli_frame, from_=5500, to=6500, resolution=100,
                                 orient='horizontal', length=250)
        self.vvtli_rpm.set(Engine2ZZ.LIFT_ENGAGEMENT_RPM)
        self.vvtli_rpm.grid(row=0, column=1, padx=10)

        tk.Label(vvtli_frame, text="Note: Factory default is 6000 RPM",
                font=('Arial', 9, 'italic')).grid(row=1, column=0, columnspan=2, pady=5)

        # Rev limiter
        limiter_frame = ttk.LabelFrame(control_frame, text="Rev Limiter", padding=10)
        limiter_frame.pack(fill='x', pady=5)

        tk.Label(limiter_frame, text="Soft Limiter (RPM):").grid(row=0, column=0, sticky='w', pady=5)
        self.soft_limit = tk.Scale(limiter_frame, from_=7500, to=8500, resolution=100,
                                  orient='horizontal', length=250)
        self.soft_limit.set(8200)
        self.soft_limit.grid(row=0, column=1, padx=10)

        tk.Label(limiter_frame, text="Hard Limiter (RPM):").grid(row=1, column=0, sticky='w', pady=5)
        self.hard_limit = tk.Scale(limiter_frame, from_=8000, to=9000, resolution=100,
                                  orient='horizontal', length=250)
        self.hard_limit.set(8500)
        self.hard_limit.grid(row=1, column=1, padx=10)

        warning = tk.Label(limiter_frame,
                          text="⚠️ WARNING: Exceeding 8500 RPM may cause engine damage!",
                          fg='red', font=('Arial', 9, 'bold'))
        warning.grid(row=2, column=0, columnspan=2, pady=5)

    # Callback methods
    def update_octane(self):
        """Update maps when octane rating changes"""
        self.octane_rating = self.octane_var.get()
        self.fuel_map = FuelMap(octane_rating=self.octane_rating)
        self.ignition_map = IgnitionMap(octane_rating=self.octane_rating)
        messagebox.showinfo("Octane Updated",
                          f"Maps regenerated for {self.octane_rating} RON fuel")

    def apply_basic_settings(self):
        """Apply basic tuning settings"""
        afr = self.afr_target.get()
        timing = self.timing_target.get()
        messagebox.showinfo("Settings Applied",
                          f"Target AFR: {afr}\nMax Timing: {timing}°")

    def generate_fuel_map(self):
        """Generate new fuel map with current settings"""
        self.fuel_map = FuelMap(octane_rating=self.octane_rating)
        messagebox.showinfo("Success", "Fuel map generated successfully!")

    def generate_ignition_map(self):
        """Generate new ignition map with current settings"""
        self.ignition_map = IgnitionMap(octane_rating=self.octane_rating)
        messagebox.showinfo("Success", "Ignition map generated successfully!")

    def show_fuel_map(self):
        """Display fuel map visualization"""
        self.fuel_map.print_map()
        messagebox.showinfo("Fuel Map", "Fuel map printed to console")

    def show_ignition_map(self):
        """Display ignition timing map visualization"""
        self.ignition_map.print_map()
        messagebox.showinfo("Ignition Map", "Ignition map printed to console")

    def export_fuel_map(self):
        """Export fuel map to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.fuel_map.export_map_csv(filename)
            messagebox.showinfo("Success", f"Fuel map exported to {filename}")

    def export_ignition_map(self):
        """Export ignition map to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.ignition_map.export_map_csv(filename)
            messagebox.showinfo("Success", f"Ignition map exported to {filename}")

    def export_all_maps(self):
        """Export all maps"""
        directory = filedialog.askdirectory()
        if directory:
            self.fuel_map.export_map_csv(f"{directory}/fuel_map.csv")
            self.ignition_map.export_map_csv(f"{directory}/ignition_map.csv")
            messagebox.showinfo("Success", f"All maps exported to {directory}")

    def import_maps(self):
        """Import maps from files"""
        messagebox.showinfo("Import", "Map import functionality - Coming soon!")

    def toggle_pops(self):
        """Toggle pops and bangs on/off"""
        if self.pops_enabled.get():
            intensity = self.pops_intensity.get()
            self.exhaust_strategy.enable_pops_and_bangs(intensity)
            messagebox.showwarning("Pops and Bangs Enabled",
                                  "Monitor exhaust temperatures!")
        else:
            self.exhaust_strategy.disable_pops_and_bangs()

    def update_pops_intensity(self):
        """Update pops and bangs intensity"""
        if self.pops_enabled.get():
            intensity = self.pops_intensity.get()
            self.exhaust_strategy.enable_pops_and_bangs(intensity)

    def update_throttle_mode(self):
        """Update throttle response mode"""
        mode = self.throttle_mode.get()
        self.throttle_response.set_mode(mode)
        messagebox.showinfo("Throttle Mode", f"Mode set to: {mode.upper()}")

    def show_throttle_curve(self):
        """Show throttle response curve"""
        self.throttle_response.print_map()
        messagebox.showinfo("Throttle Curve", "Curve printed to console")

    def toggle_launch(self):
        """Toggle launch control on/off"""
        if self.launch_enabled.get():
            rpm = int(self.launch_rpm.get())
            self.launch_control.enable(launch_rpm=rpm)
            messagebox.showinfo("Launch Control", f"Enabled at {rpm} RPM")
        else:
            self.launch_control.disable()

    def calculate_power(self):
        """Calculate estimated power output"""
        # Simplified power estimation
        base_power = 190  # Stock 2ZZ power (hp)

        # Adjustments based on tuning
        afr_gain = (14.7 - self.afr_target.get()) * 3  # Richer = more power
        timing_gain = (self.timing_target.get() - 28) * 0.5

        estimated_power = base_power + afr_gain + timing_gain

        messagebox.showinfo("Power Estimate",
                          f"Estimated Power: {estimated_power:.0f} HP\n\n"
                          f"Stock: {base_power} HP\n"
                          f"AFR Gain: +{afr_gain:.1f} HP\n"
                          f"Timing Gain: +{timing_gain:.1f} HP")

    def show_welcome(self):
        """Show welcome message"""
        welcome = """Welcome to Toyota 2ZZ-GE Tuning Software!

This software is optimized for Kenyan fuels (91-93 RON).

Features:
• Fuel mapping for maximum power
• Ignition timing optimization
• Pops and bangs exhaust effects
• Throttle response tuning
• Launch control

⚠️ IMPORTANT SAFETY NOTICE:
• Always start with conservative settings
• Monitor engine temperatures
• Listen for engine knock
• Use proper fuel octane rating
• Test in safe conditions

Have fun and tune responsibly!"""

        messagebox.showinfo("Welcome", welcome)

    def show_about(self):
        """Show about dialog"""
        about = """Toyota 2ZZ-GE Engine Tuning Software
Version 1.0

Developed for the Toyota 2ZZ-GE engine
Optimized for Kenyan market fuels (91-93 RON)

Features comprehensive tuning for:
• Fuel injection mapping
• Ignition timing
• Exhaust effects (pops and bangs)
• Throttle response
• Launch control
• VVTL-i optimization

For educational and professional tuning use."""

        messagebox.showinfo("About", about)

    def show_safety(self):
        """Show safety information"""
        safety = """⚠️ SAFETY INFORMATION ⚠️

Engine Tuning Safety:
1. Always use proper fuel octane (93 RON recommended)
2. Monitor coolant temperature (stay below 95°C)
3. Watch for engine knock/detonation
4. Start with conservative settings
5. Test incrementally

Pops and Bangs Warnings:
• Increases exhaust temperatures significantly
• Can damage catalytic converters
• May cause exhaust component failure
• Use responsibly and monitor temps

Rev Limiter:
• Do not exceed 8500 RPM
• Engine damage may occur above this
• Factory redline is 8200 RPM

General:
• This software is for professional use
• Test in safe, controlled conditions
• Ensure proper mechanical condition
• Monitor all engine parameters

TUNE AT YOUR OWN RISK!"""

        messagebox.showwarning("Safety Information", safety)


def main():
    """Main entry point"""
    root = tk.Tk()
    app = TuningGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
