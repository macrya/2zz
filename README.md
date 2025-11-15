# Toyota 2ZZ-GE Engine Tuning Software

Professional ECU tuning software specifically designed for the Toyota 2ZZ-GE engine, optimized for Kenyan market fuels (91-93 RON) and maximum power output.

## Features

### Core Tuning Capabilities
- **Fuel Mapping**: Optimized AFR tables for Kenyan fuel grades (91-93 RON)
- **Ignition Timing**: Advanced timing maps with knock protection
- **Pops and Bangs**: Exhaust overrun effects with adjustable intensity
- **Idle Control**: PID-based idle stabilization system
- **Throttle Response**: Multiple modes (Eco, Normal, Sport, Track)
- **Launch Control**: RPM-limited standing starts for optimal traction
- **VVTL-i Optimization**: Variable valve timing and lift control
- **Rev Limiter**: Configurable soft and hard RPM limits

### Interfaces
- **GUI Application**: Full-featured graphical interface with real-time visualization
- **CLI Tool**: Command-line interface for quick map generation and export
- **Interactive Mode**: Step-by-step tuning wizard

### Export Formats
- CSV files for spreadsheet analysis
- JSON format for ECU flashing tools
- Binary map data (coming soon)

## Engine Specifications

**Toyota 2ZZ-GE**
- Displacement: 1.8L (1796cc)
- Configuration: Inline-4
- Bore × Stroke: 82.0mm × 85.0mm
- Compression Ratio: 11.5:1
- Redline: 8200 RPM
- VVTL-i Engagement: 6000 RPM
- Stock Power: ~190 HP @ 7600 RPM
- Stock Torque: ~133 lb-ft @ 6800 RPM

**Found in:**
- Toyota Celica GT-S (2000-2005)
- Lotus Elise/Exige
- Toyota Matrix XRS
- Pontiac Vibe GT

## Installation

### Requirements
- Python 3.7 or higher
- NumPy
- Matplotlib
- Tkinter (usually included with Python)

### Install Dependencies

```bash
# Install required packages
pip install numpy matplotlib

# For Ubuntu/Debian users, if tkinter is not installed:
sudo apt-get install python3-tk
```

### Running the Software

```bash
# Launch GUI application
python3 tuning_gui.py

# Or use command-line interface
python3 tune_cli.py --help
```

## Usage

### GUI Application

```bash
python3 tuning_gui.py
```

The GUI provides six main tabs:
1. **Basic Tuning**: Fuel octane selection and core parameters
2. **Fuel Mapping**: AFR targets and fuel system configuration
3. **Ignition Timing**: Timing strategy and knock protection
4. **Exhaust Effects**: Pops and bangs configuration
5. **Throttle & Launch**: Response modes and launch control
6. **Advanced**: VVTL-i control and rev limiter settings

### Command-Line Interface

```bash
# Display engine information
python3 tune_cli.py --info

# Generate tuning maps for 93 RON fuel
python3 tune_cli.py --generate 93

# Display fuel map for 91 RON
python3 tune_cli.py --fuel-map 91

# Display ignition timing map
python3 tune_cli.py --ignition-map 93

# Export maps to specific directory
python3 tune_cli.py --generate 93 --output ./tuning_maps

# Interactive mode
python3 tune_cli.py --interactive

# Display tuning guide
python3 tune_cli.py --guide
```

## Tuning Guide for Kenyan Conditions

### Fuel Selection

**Kenya Fuel Grades:**
- **Regular**: 91 RON
- **Premium**: 93 RON (Recommended for maximum power)

**Recommendations:**
- Use 93 RON for aggressive tuning and maximum power
- Use 91 RON for conservative daily driving tune
- Never use fuel below 91 RON with performance tuning
- Consider altitude: Nairobi is at 1,795m elevation

### AFR Targets by Condition

| Condition | Target AFR | Lambda | Purpose |
|-----------|-----------|---------|----------|
| Idle | 14.7 | 1.00 | Stoichiometric, smooth idle |
| Cruise | 15.5 | 1.05 | Lean for fuel economy |
| Part Throttle | 14.7 | 1.00 | Balanced performance |
| WOT (< 6000 RPM) | 12.5 | 0.85 | Rich for power |
| WOT (> 6000 RPM) | 12.0 | 0.82 | Extra rich for safety |

### Ignition Timing Recommendations

**93 RON (Premium):**
- Idle: 10-15° BTDC
- Cruise: 28-32° BTDC
- WOT (Low RPM): 18-22° BTDC
- WOT (High RPM): 24-28° BTDC
- VVTL-i Zone: 25-28° BTDC

**91 RON (Regular):**
- Reduce all values by 3-4 degrees
- Max advance: 28° BTDC
- More conservative at high load

### Pops and Bangs Configuration

**Intensity Levels:**

| Level | Timing Retard | Min RPM | Character |
|-------|--------------|---------|-----------|
| Mild | 10° | 3500 | Subtle pops |
| Medium | 20° | 3000 | Moderate bangs |
| Aggressive | 30° | 2500 | Loud bangs |

**⚠️ WARNING:**
- Increases exhaust temperatures significantly
- Can damage catalytic converters
- Not recommended for daily driving
- Monitor exhaust temps constantly

### Throttle Response Modes

- **Eco**: Gradual response, delayed power delivery, best MPG
- **Normal**: Linear 1:1 pedal-to-throttle mapping
- **Sport**: Aggressive response, earlier power (recommended)
- **Track**: Maximum aggression, instant throttle response

### Launch Control

**Recommended Settings:**
- **Street Tires**: 4500-5000 RPM
- **Performance Tires**: 5000-5500 RPM
- **Slicks/Track**: 5500-6000 RPM

Higher RPM = more wheelspin, lower = better traction

## Advanced Features

### VVTL-i Tuning
- Stock engagement: 6000 RPM
- Adjustable range: 5500-6500 RPM
- Earlier engagement = broader powerband
- Later engagement = more top-end power

### Rev Limiter
- Soft limit (ignition cut): 8200 RPM (stock)
- Hard limit (fuel cut): 8500 RPM
- **WARNING**: Do not exceed 8500 RPM!

### Knock Protection
- Real-time knock detection
- Automatic timing retard
- Configurable sensitivity
- Recovery rate adjustment

## Safety Information

### ⚠️ CRITICAL SAFETY WARNINGS

1. **Engine Damage Risk**
   - Always use proper fuel octane rating
   - Never exceed safe RPM limits
   - Monitor all engine temperatures
   - Listen for engine knock/detonation

2. **Temperature Limits**
   - Coolant: < 95°C (warning at 95°C, critical at 105°C)
   - Intake air: < 50°C (warning at 45°C)
   - Exhaust: < 900°C (critical for pops and bangs)

3. **Fuel System**
   - Minimum AFR: 10.5 (too rich damages engine)
   - Maximum AFR at WOT: 13.0 (too lean causes detonation)
   - Never run lean at high load!

4. **Ignition Timing**
   - Watch for knock constantly
   - Start conservative, increase gradually
   - Retard immediately if knock detected
   - Use proper octane fuel

5. **Testing Procedure**
   - Always test in safe, controlled environment
   - Start with conservative settings
   - Monitor all parameters
   - Increase performance incrementally
   - Back off immediately if issues arise

### Legal Disclaimer

**This software is for educational and professional tuning purposes only.**

- User assumes all responsibility for engine tuning
- Improper tuning can cause severe engine damage
- May void manufacturer warranty
- May not be street legal in all jurisdictions
- Emissions compliance is user's responsibility
- No warranty or guarantee is provided

**USE AT YOUR OWN RISK**

## Frequently Asked Questions

### Q: Will this damage my engine?
A: Improper tuning can damage any engine. Always start conservative, use proper fuel, monitor all parameters, and tune incrementally.

### Q: What fuel should I use in Kenya?
A: We recommend 93 RON (Premium) for performance tuning. 91 RON can be used with conservative settings.

### Q: Can I use this for daily driving?
A: Yes, but disable aggressive features like pops and bangs. Use Sport or Normal throttle mode.

### Q: Will this work with a stock ECU?
A: This software generates tuning maps. You'll need ECU flashing tools or a standalone ECU to apply them.

### Q: How much power will I gain?
A: Stock 2ZZ makes ~190 HP. With proper tuning, expect 200-210 HP on stock internals. Forced induction can achieve much more.

### Q: Is the 2ZZ reliable when tuned?
A: The 2ZZ is very robust when properly tuned with quality fuel. Avoid excessive timing advance and lean conditions.

### Q: What about altitude in Nairobi?
A: The software includes altitude corrections. At 1,795m, atmospheric pressure is ~82% of sea level.

### Q: Can I turbocharged the 2ZZ?
A: Yes! The 2ZZ responds well to forced induction. Lower compression ratio recommended for high boost.

## Technical Details

### Fuel Map Resolution
- RPM breakpoints: 17 points (800-8200 RPM)
- Load breakpoints: 11 points (0-100%)
- Total cells: 187 calibration points

### Ignition Map Resolution
- RPM breakpoints: 17 points (800-8200 RPM)
- Load breakpoints: 11 points (0-100%)
- Total cells: 187 calibration points

### Calculation Methods
- Fuel: Volumetric efficiency based
- Timing: Load and RPM interpolated
- Corrections: Temperature, altitude, knock

## Project Structure

```
2zz/
├── engine_specs.py          # Engine specifications and limits
├── fuel_maps.py             # Fuel mapping system
├── ignition_maps.py         # Ignition timing maps
├── pops_and_bangs.py        # Exhaust effects system
├── idle_and_throttle.py     # Idle control and throttle response
├── tuning_gui.py            # GUI application
├── tune_cli.py              # Command-line interface
└── README.md                # This file
```

## Contributing

This is a specialized tuning tool for the 2ZZ-GE engine. Contributions are welcome:

- Bug fixes
- Feature enhancements
- Additional safety checks
- ECU integration improvements
- Documentation updates

## Credits

Developed for the Toyota 2ZZ-GE enthusiast community.

Special consideration for Kenyan market fuel specifications and operating conditions.

## Version History

**v1.0** (2025)
- Initial release
- Complete fuel and ignition mapping
- Pops and bangs functionality
- GUI and CLI interfaces
- Kenyan fuel optimization

## Support

For issues, questions, or tuning support:
- Review the documentation thoroughly
- Check safety guidelines
- Start with conservative settings
- Test incrementally

## License

This software is provided as-is for educational and professional use.

---

**Happy Tuning! Drive Safe! 🏁**

*Optimized for the greatest naturally aspirated 4-cylinder engine ever made.*
