# Installation Guide - Toyota 2ZZ-GE Tuning Software

Complete installation instructions for the Toyota 2ZZ-GE Engine Tuning Software.

## System Requirements

### Minimum Requirements
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: Version 3.7 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 100MB for software + space for tuning maps
- **Display**: 1024x768 minimum resolution (1920x1080 recommended for GUI)

### Software Dependencies
- Python 3.7+
- NumPy (numerical computing)
- Matplotlib (visualization)
- Tkinter (GUI framework - usually included with Python)

## Installation Steps

### 1. Install Python

#### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run the installer
3. **IMPORTANT**: Check "Add Python to PATH" during installation
4. Verify installation:
   ```cmd
   python --version
   ```

#### macOS
```bash
# Using Homebrew (recommended)
brew install python3

# Verify installation
python3 --version
```

#### Linux (Ubuntu/Debian)
```bash
# Update package list
sudo apt update

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-tk

# Verify installation
python3 --version
```

### 2. Download Tuning Software

```bash
# Clone or download the repository
cd ~/
git clone <repository-url> 2zz-tuning
cd 2zz-tuning
```

Or manually download and extract the files to a directory.

### 3. Install Dependencies

```bash
# Navigate to the software directory
cd 2zz-tuning

# Install required Python packages
pip3 install -r requirements.txt

# Or install manually:
pip3 install numpy matplotlib
```

#### Troubleshooting Dependencies

**If you get "pip: command not found":**
```bash
# Linux/macOS
python3 -m pip install -r requirements.txt

# Windows
python -m pip install -r requirements.txt
```

**If tkinter is not available (Linux only):**
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch Linux
sudo pacman -S tk
```

### 4. Make Scripts Executable (Linux/macOS)

```bash
chmod +x tune_cli.py
chmod +x example_tune.py
```

### 5. Verify Installation

```bash
# Test CLI
python3 tune_cli.py --info

# Run example script
python3 example_tune.py

# Launch GUI (optional test)
python3 tuning_gui.py
```

## Quick Start

### Using the GUI

```bash
python3 tuning_gui.py
```

The GUI will open with tabs for all tuning features.

### Using the Command Line

```bash
# Display engine info
python3 tune_cli.py --info

# Generate maps for 93 RON fuel
python3 tune_cli.py --generate 93

# Interactive mode
python3 tune_cli.py --interactive
```

### Running Examples

```bash
# Run comprehensive examples
python3 example_tune.py
```

This will generate example tuning maps and demonstrate all features.

## Configuration

### Setting Default Fuel Octane

Edit `tune_cli.py` or use command-line arguments:

```bash
# For 93 RON (Premium)
python3 tune_cli.py --generate 93

# For 91 RON (Regular)
python3 tune_cli.py --generate 91
```

### Output Directory

```bash
# Specify custom output directory
python3 tune_cli.py --generate 93 --output ./my_tunes
```

## File Structure

After installation, you should have:

```
2zz-tuning/
├── engine_specs.py          # Engine specifications
├── fuel_maps.py             # Fuel mapping system
├── ignition_maps.py         # Ignition timing maps
├── pops_and_bangs.py        # Exhaust effects
├── idle_and_throttle.py     # Idle and throttle control
├── tuning_gui.py            # GUI application
├── tune_cli.py              # CLI interface
├── example_tune.py          # Example demonstrations
├── requirements.txt         # Python dependencies
├── README.md                # Main documentation
└── INSTALLATION.md          # This file
```

## Creating Desktop Shortcuts

### Windows

1. Right-click on desktop → New → Shortcut
2. Location: `C:\Python3X\python.exe "C:\path\to\tuning_gui.py"`
3. Name it "2ZZ Tuning Software"

### macOS

Create a shell script:

```bash
#!/bin/bash
cd ~/2zz-tuning
python3 tuning_gui.py
```

Save as `2ZZ-Tuning.command`, make executable:
```bash
chmod +x 2ZZ-Tuning.command
```

### Linux

Create a .desktop file:

```bash
nano ~/.local/share/applications/2zz-tuning.desktop
```

Add:
```ini
[Desktop Entry]
Type=Application
Name=2ZZ Tuning Software
Exec=python3 /home/username/2zz-tuning/tuning_gui.py
Icon=utilities-terminal
Terminal=false
Categories=Development;
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'numpy'"

**Solution:**
```bash
pip3 install numpy matplotlib
```

### "ModuleNotFoundError: No module named 'tkinter'"

**Linux Solution:**
```bash
sudo apt install python3-tk
```

**macOS:** Should be included with Python. Reinstall Python from python.org if needed.

**Windows:** Reinstall Python and ensure "tcl/tk and IDLE" is selected.

### GUI doesn't open

1. Verify tkinter is installed:
   ```bash
   python3 -c "import tkinter; print('OK')"
   ```

2. Try CLI interface instead:
   ```bash
   python3 tune_cli.py --interactive
   ```

### Permission Denied (Linux/macOS)

```bash
chmod +x tune_cli.py
chmod +x example_tune.py
```

### Maps not generating

1. Check write permissions in output directory
2. Ensure numpy is installed correctly
3. Try specifying absolute path:
   ```bash
   python3 tune_cli.py --generate 93 --output /home/user/Desktop
   ```

## Updating

To update to the latest version:

```bash
cd 2zz-tuning
git pull origin main

# Reinstall dependencies
pip3 install -r requirements.txt --upgrade
```

## Uninstallation

To remove the software:

```bash
# Remove software directory
rm -rf ~/2zz-tuning

# Optionally remove Python packages
pip3 uninstall numpy matplotlib
```

## Virtual Environment (Recommended for Advanced Users)

Using a virtual environment keeps dependencies isolated:

```bash
# Create virtual environment
python3 -m venv 2zz-env

# Activate it
# Linux/macOS:
source 2zz-env/bin/activate
# Windows:
2zz-env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run software
python tuning_gui.py
```

## Next Steps

After successful installation:

1. **Read the documentation**: Review README.md thoroughly
2. **Run examples**: Execute `example_tune.py` to see all features
3. **Start with CLI**: Use `tune_cli.py --guide` for tuning guide
4. **Try the GUI**: Launch `tuning_gui.py` for interactive tuning
5. **Generate maps**: Create maps for your fuel octane rating
6. **Review safety info**: Read all safety warnings before tuning

## Getting Help

If you encounter issues:

1. Check this installation guide
2. Review README.md FAQ section
3. Verify all dependencies are installed
4. Check Python version (must be 3.7+)
5. Try the CLI if GUI doesn't work
6. Check file permissions

## System-Specific Notes

### Kenya-Specific Considerations

- **Altitude**: Nairobi is at 1,795m - software includes altitude corrections
- **Fuel**: 91 RON (Regular) and 93 RON (Premium) available
- **Temperature**: Typical ambient 15-30°C - excellent for tuning
- **Humidity**: Generally low - good for naturally aspirated engines

### Recommended Configuration for Kenya

```bash
# Generate conservative street tune for 93 RON
python3 tune_cli.py --generate 93 --output ./nairobi_tune

# For high-altitude areas, maps already include corrections
```

## Performance Tips

- **Use 93 RON fuel** for best results
- **Monitor all temperatures** during tuning
- **Start conservative** and increase performance gradually
- **Test at similar altitude** to where you'll drive
- **Allow engine to warm up** before performance testing

---

**Installation complete! Ready to tune your 2ZZ-GE! 🏁**

For tuning guidance, run:
```bash
python3 tune_cli.py --guide
```
