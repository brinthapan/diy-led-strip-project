# Quick Start Guide 🚀

Follow these simple steps to get your LED sync system running in 15 minutes!

## Prerequisites Checklist ✓

- [ ] ESP32 board
- [ ] WS2812B LED strip
- [ ] 5V power supply
- [ ] USB cable for ESP32
- [ ] Windows 10/11 PC
- [ ] Python 3.8+ installed

## Installation (5 minutes)

### 1. Install Python Dependencies

Simply double-click `setup.bat` in this folder. It will:
- Check Python installation
- Install all required packages
- Show completion message

Or manually run:
```bash
pip install -r requirements.txt
```

### 2. Flash ESP32 Firmware (5 minutes)

#### Using Arduino IDE (Easiest):

1. Download Arduino IDE from https://www.arduino.cc/en/software
2. Open Arduino IDE
3. Go to: **File → Preferences**
4. Paste in "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
5. Click OK
6. Go to: **Tools → Board Manager**
7. Search "ESP32" and install latest version
8. Go to: **Tools → Manage Libraries**
9. Search "Adafruit NeoPixel" and install
10. Open `ESP32_LED_Control.ino` in Arduino IDE
11. Connect ESP32 to USB
12. Select: **Tools → Board → ESP32** (your variant)
13. Select: **Tools → Port → COM#** (your port)
14. Click **Upload** (→ button)
15. Wait for "Hard resetting via RTS pin..." message

✅ ESP32 is now flashed!

### 3. Hardware Wiring (3 minutes)

Connect:
```
ESP32 GPIO5 → WS2812B DIN (data in)
ESP32 GND → WS2812B GND
5V PSU → WS2812B 5V
5V PSU GND → ESP32 GND
```

### 4. Run the Application (1 minute)

Simply run:
```bash
python main.py
```

**Or double-click:** `start.bat` (create it with content below)

## First Run Checklist

1. **Connect ESP32**
   - Click "Refresh Ports"
   - Select your COM port
   - Click "Connect"
   - Status should show "Connected: COMX" in green

2. **Test LEDs**
   - You should see at least one LED turn on
   - If not, check power and wiring

3. **Start Sync**
   - Click "Start Sync"
   - LEDs should now follow your screen colors!

## Common Issues & Quick Fixes

| Problem | Fix |
|---------|-----|
| "No ports available" | Check USB cable, install ESP32 driver |
| LEDs not lighting up | Verify wiring polarity, check power supply |
| Wrong colors | Increase saturation slider to 1.2-1.5 |
| Flickering | Increase smoothing to 50-70% |
| Slow/laggy | Reduce update interval to 20-30ms |
| High CPU usage | Use custom capture region instead of full screen |

## One-Click Launcher (Optional)

Create `start.bat` in this folder:
```batch
@echo off
python main.py
pause
```

Then double-click `start.bat` to run the app.

## Customization Tips

### Adjust LED Count
Edit `ESP32_LED_Control.ino`:
```cpp
#define NUM_LEDS 60  // Change to your LED count
```
Then re-upload to ESP32.

### Change GPIO Pin
Edit `ESP32_LED_Control.ino`:
```cpp
#define LED_PIN 5  // Use GPIO4, 12, 13, 14, 15, 21, 22, 25, 26, 27, etc.
```

### Performance Tweaks
- **Update Interval**: Lower for faster response (10-20ms), higher for less CPU (50-100ms)
- **Smoothing**: Higher values (50-80%) reduce flickering
- **Custom Region**: Select only the portion of screen you care about

## Next Steps

- Read `README.md` for detailed documentation
- Explore color processing settings
- Try different smoothing and brightness values
- Create custom animations by modifying ESP32 code

## Support

**ESP32 won't upload?**
- Try different USB port
- Check Device Manager for COM ports
- Install CH340 driver if needed

**Stuck?**
- Check README.md Troubleshooting section
- Verify hardware connections
- Test with Arduino Serial Monitor

---

**You're all set! Enjoy your synchronized LED lighting! 🎨💡**
