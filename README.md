# Screen Color LED Sync System 🎨💡

A real-time desktop application that captures your monitor's screen colors and synchronizes them with WS2812B RGB LED strips controlled via ESP32.

## Features ✨

- **Real-time Screen Capture**: Captures screen colors at customizable intervals
- **Smart Color Sampling**: Uses K-means clustering to extract dominant colors
- **Smooth Transitions**: Built-in exponential smoothing for flicker-free color changes
- **Adjustable Settings**:
  - Brightness control (0-255)
  - Saturation adjustment (0-2x)
  - Color smoothing (0-100%)
  - Custom capture regions
  - Update interval tuning
- **Attractive Modern UI**: Dark-themed PyQt5 interface with real-time preview
- **Multiple Color Extraction**: Choose between 1-5 dominant colors
- **Serial Communication**: Reliable USB communication with ESP32

## Hardware Requirements 🛠️

### Components:
1. **ESP32 Development Board**
   - Can be any ESP32 variant (ESP32, ESP32-S3, etc.)
   - USB connection to PC

2. **WS2812B LED Strip**
   - 5V addressable RGB LED strip
   - Any length (configure `NUM_LEDS` in Arduino code)
   - 3 wires: GND, 5V, DIN (data in)

3. **Power Supply**
   - 5V power supply (minimum 1A, or higher depending on LED count)
   - Recommended: adjustable power supply for safety

4. **Optional: Level Shifter**
   - 3.3V to 5V level shifter for GPIO5 (optional but recommended)
   - Protects both ESP32 and LED strip

### Wiring Diagram:

```
ESP32 GPIO5 ----[Level Shifter]---- WS2812B DIN
ESP32 GND ----------------------- WS2812B GND
                                 Power Supply GND
5V Power Supply ------------------- WS2812B 5V
```

## Software Requirements 📋

### System:
- Windows 10/11 with Python 3.8+
- USB driver for ESP32 (usually automatic on Windows)

### Python Packages:
- PyQt5: GUI framework
- OpenCV: Screen capture and image processing
- PySerial: USB communication
- NumPy: Fast array operations
- mss: Fast screen capture
- Pillow: Image processing

## Installation Guide 📦

### Step 1: Clone/Download Project
```bash
cd "c:\Users\YourUsername\OneDrive\Desktop\diy light project"
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

If you encounter issues with PyQt5, try:
```bash
pip install --upgrade PyQt5
```

### Step 3: Flash ESP32 Firmware

**Option A: Using Arduino IDE (Recommended)**

1. Download Arduino IDE from [arduino.cc](https://www.arduino.cc/en/software)

2. Install ESP32 board support:
   - Open Arduino IDE
   - Go to: File → Preferences
   - Add to "Additional Board Manager URLs": 
     ```
     https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
     ```
   - Go to: Tools → Board Manager
   - Search for "ESP32" and install "esp32 by Espressif Systems"

3. Install Adafruit NeoPixel Library:
   - Sketch → Include Library → Manage Libraries
   - Search for "Adafruit NeoPixel"
   - Install "Adafruit NeoPixel by Adafruit"

4. Configure for your ESP32:
   - Tools → Board → Select your ESP32 variant
   - Tools → Port → Select COM port
   - Tools → Upload Speed → 921600

5. Upload the sketch:
   - Open `ESP32_LED_Control.ino`
   - Click Upload (→ button)
   - Wait for "Hard resetting via RTS pin..." message

**Option B: Using PlatformIO**

1. Open `ESP32_LED_Control.ino` in VS Code with PlatformIO extension
2. Click "Upload" in the bottom toolbar
3. Select your ESP32 board and port when prompted

### Step 4: Configure GPIO Pin (if needed)

In `ESP32_LED_Control.ino`, modify if using a different GPIO:
```cpp
#define LED_PIN 5  // Change to your GPIO number
```

Common ESP32 GPIO options: 4, 5, 12, 13, 14, 15, 21, 22, 25, 26, 27

### Step 5: Set LED Strip Length

In `ESP32_LED_Control.ino`:
```cpp
#define NUM_LEDS 60  // Change to your LED count
```

## Usage Guide 🚀

### Running the Application

```bash
python main.py
```

### Interface Overview

**Left Panel:**
- **Screen Preview**: Real-time preview of captured screen region
- **Current Color**: Displays RGB and HEX values of detected color
- **Device Connection**: Manage ESP32 connection

**Right Panel:**
- **Capture Settings**: Adjust update interval and dominant color count
- **Color Processing**: Brightness, saturation, and smoothing controls
- **Capture Region**: Optional custom region selection
- **Start/Stop Sync**: Toggle synchronization

### Step-by-Step Usage

1. **Connect ESP32**:
   - Plug ESP32 into USB port
   - Click "Refresh Ports"
   - Select COM port from dropdown
   - Click "Connect"
   - Status should show "Connected: COMX"

2. **Configure Settings** (optional):
   - Adjust brightness if LEDs are too bright
   - Enable smoothing for flicker-free transitions
   - Set update interval based on system performance

3. **Start Synchronization**:
   - Click "Start Sync" button
   - LEDs should light up with screen colors
   - Adjust settings in real-time

4. **Optimize Performance**:
   - If colors lag, reduce "Update Interval"
   - If flickering, increase "Smoothing" value
   - Use custom capture region to focus on specific screen area

## Advanced Settings 🎯

### Smoothing Algorithm
Exponential smoothing formula:
```
new_color = last_color × (1 - smoothing) + current_color × smoothing
```
- **0%**: No smoothing (can flicker)
- **30%**: Good balance (default)
- **100%**: Maximum smoothing (slower response)

### Update Interval
- **10-20ms**: High response, more CPU usage
- **30-50ms**: Default, good performance
- **100+ms**: Lower CPU usage, slower response

### Brightness Control
- **0-127**: Dim (for ambient lighting)
- **128-200**: Normal
- **201-255**: Full brightness

### Custom Capture Region
Use to focus on specific screen areas:
- Top-left corner of window: (0, 0)
- Common: (0, 0, 1920, 1080) for full 1920x1080 monitor

## Troubleshooting 🔧

### ESP32 Not Detected
- Check USB cable (data cable, not charging only)
- Install CH340 driver if needed: [CH340 Driver](https://sparks.gogo.co.nz/ch340.html)
- Try different USB port
- Restart Arduino IDE

### LEDs Not Lighting Up
1. Verify wiring (check polarity)
2. Check `NUM_LEDS` value matches your strip
3. Verify power supply has sufficient amperage
4. Check GPIO pin number in code
5. Try uploading example from Adafruit NeoPixel library

### Colors Look Wrong
- Adjust saturation slider (increase for more vibrant colors)
- Adjust brightness slider
- Try enabling smoothing
- Verify LED strip direction (data flows in correct direction)

### Flickering
- Increase smoothing value (30-70%)
- Reduce update interval
- Ensure stable power supply
- Add capacitor across 5V and GND near LED strip

### Connection Issues
- Reconnect COM port
- Restart application
- Restart ESP32 (press RESET button)
- Verify serial communication works (use Arduino Serial Monitor)

### High CPU Usage
- Increase update interval
- Reduce screen capture region size
- Close other applications
- Disable smoothing temporarily

## Performance Tips ⚡

1. **Use Capture Region**: Instead of full screen, select specific area
2. **Adjust Update Interval**: Higher values = lower CPU usage
3. **Reduce LED Count**: Fewer LEDs = faster updates
4. **Close Browser Tabs**: Heavy animations can impact performance
5. **Monitor Preview**: Can be disabled in future versions to save CPU

## Advanced Features 🚀

### Custom Animations (ESP32 Side)

Uncomment in `ESP32_LED_Control.ino`:

**Fade Transitions**:
```cpp
// Uncomment updateLEDsWithFade() for smooth fading
void updateLEDsWithFade() { ... }
```

**Rainbow Effect**:
```cpp
// Uncomment rainbowEffect() for automatic rainbow
void rainbowEffect() { ... }
```

Modify these functions to create:
- Breathing effects
- Pulse animations
- Chasing patterns
- Color gradients

### Multiple LED Zones

Modify `updateLEDs()` to control different LED sections:
```cpp
// Zone 1: LEDs 0-19
// Zone 2: LEDs 20-39
// Zone 3: LEDs 40-59
```

### Synchronize with Multiple Monitors

Run multiple instances with different capture regions:
```bash
python main.py  # Monitor 1
python main.py  # Monitor 2 (with different settings)
```

## Serial Protocol 📡

The Python app sends commands in this format:
```
FF,RR,GG,BB\n
```

Where:
- `FF`: Sync marker (hex)
- `RR`: Red value (00-FF hex)
- `GG`: Green value (00-FF hex)
- `BB`: Blue value (00-FF hex)

Example: `FF,FF,00,00` = Red (255, 0, 0)

You can send commands manually using Arduino Serial Monitor:
```
FF,FF,00,00  // Red
FF,00,FF,00  // Green
FF,00,00,FF  // Blue
FF,FF,FF,00  // Yellow
```

## File Structure 📁

```
diy light project/
├── main.py                 # Main Python application
├── ESP32_LED_Control.ino   # ESP32 Arduino firmware
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Future Enhancements 🔮

- [ ] Multiple ESP32 device support
- [ ] Preset color profiles
- [ ] Advanced animation modes
- [ ] Audio-reactive effects
- [ ] Time-based scheduling
- [ ] Settings persistence
- [ ] Mac/Linux compatibility
- [ ] Mobile app control

## FAQ 🤔

**Q: Can I use a different LED strip?**
A: Yes, modify the library in Arduino code. Supported types: APA102, SK6812, etc.

**Q: How many LEDs can I use?**
A: Limited by ESP32 memory (~600-1000 LEDs), and USB power (~5A max)

**Q: Can I run this on Mac/Linux?**
A: Python code is compatible, but requires testing. Main issue: screen capture libraries.

**Q: Is there a performance difference between GPIO pins?**
A: Minimal. Some pins have special functions. See ESP32 pinout documentation.

**Q: Can I control brightness from the app?**
A: Yes! Use the Brightness slider in the UI.

## License 📄

This project is provided as-is for personal use.

## Support 💬

For issues:
1. Check the Troubleshooting section
2. Verify hardware connections
3. Test ESP32 separately with Adafruit examples
4. Check Arduino Serial Monitor for error messages

---

**Happy LED Synchronizing! 🎨✨**
