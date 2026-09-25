# Testing & Troubleshooting Guide 🔧

## Pre-Flight Checklist

### Hardware Verification

- [ ] ESP32 board powers on (blue/red LED indicator)
- [ ] WS2812B strip has 3 wires (GND, 5V, DIN)
- [ ] Power supply can deliver required current:
  - 60 LEDs at full white = ~3.6A
  - Formula: LEDs × 60mA
- [ ] All connections are secure (no loose wires)
- [ ] USB cable is high-quality (not just charging cable)

### Software Verification

```bash
# Check Python installation
python --version

# Should show Python 3.8 or higher

# Check pip
pip --version

# Test imports
python -c "import PyQt5; print('PyQt5 OK')"
python -c "import cv2; print('OpenCV OK')"
python -c "import serial; print('PySerial OK')"
```

## Testing Sequence

### Phase 1: ESP32 Firmware Test

1. **Upload Confirmation**
   - Open Arduino Serial Monitor
   - Set baud rate to 115200
   - Should see "RGB LED System Ready"

2. **Manual LED Test**
   - In Serial Monitor, type:
     ```
     FF,FF,00,00
     ```
   - All LEDs should turn RED
   - Try: `FF,00,FF,00` (GREEN), `FF,00,00,FF` (BLUE)

3. **Serial Communication Test**
   ```
   FF,FF,FF,FF  // White
   FF,00,00,00  // Off
   FF,80,80,80  // Gray
   ```

### Phase 2: Python Application Test

1. **Start Application**
   ```bash
   python main.py
   ```
   - Window should open with dark theme
   - No crash or error messages

2. **Port Detection Test**
   - Click "Refresh Ports"
   - Your COM port should appear
   - Note: COM3, COM4, COM5 are typical

3. **Connection Test**
   - Select COM port
   - Click "Connect"
   - Status should show "Connected: COMX" in green
   - If not working, see Connection Troubleshooting below

4. **Manual Color Send Test**
   - Modify `main.py` to add manual test button
   - Or use Arduino Serial Monitor to verify communication

### Phase 3: Screen Capture Test

1. **Verify Preview**
   - Check "Screen Preview" box updates
   - Should show miniature of your screen
   - If black, camera permissions issue

2. **Color Detection Test**
   - Disable smoothing temporarily
   - Open bright colored image
   - "Current Color" display should update
   - RGB values should match image colors

3. **Smoothing Test**
   - Rapidly change screen content
   - Enable smoothing at 50%
   - LEDs should smoothly transition (no flickering)

### Phase 4: Full Synchronization Test

**Test 1: Solid Color**
- Open Notepad with white background
- Click "Start Sync"
- LEDs should turn white/bright
- Change to black background → LEDs turn off

**Test 2: Gradient**
- Open image with color gradient
- LEDs should display intermediate colors
- Test with rainbow image

**Test 3: Video**
- Play colored video content
- LEDs should respond to scene changes
- Check for lag/delay

**Test 4: Gaming/Animation**
- Open game or animation
- LEDs should track color changes
- Adjust smoothing if flickering occurs

## Detailed Troubleshooting

### ESP32 Connection Issues

**Problem: "COM port not found" or "No ports available"**

```
Solution 1: Windows Device Manager
1. Connect ESP32
2. Open Device Manager (Win+X → Device Manager)
3. Look under "Ports (COM & LPT)"
4. Should see "USB-SERIAL CH340" or similar
5. Right-click → Update driver if error
```

```
Solution 2: Install CH340 Driver
- Download: https://sparks.gogo.co.nz/ch340.html
- Install driver for Windows
- Restart computer
- Reconnect ESP32
```

```
Solution 3: Try Different USB Port
- Laptop: Try different USB ports
- Desktop: Try different USB slots (2.0 and 3.0)
- Try different USB cable (high-quality only)
```

**Problem: Upload fails in Arduino IDE**

```
Checklist:
- Board selected: Tools → Board → ESP32 Dev Module
- COM Port selected: Tools → Port → COMX
- Upload speed: 921600 or 115200
- No serial monitor open (close first)
- Different USB cable
```

**Problem: ESP32 keeps resetting**

```
Solutions:
1. Check USB power: Some USB ports insufficient
2. Try different USB port (avoid hub)
3. Add 10µF capacitor between 5V and GND
4. Update ESP32 bootloader in Arduino IDE
```

### LED Not Lighting Up

**Problem: No LEDs light up at all**

```
Diagnostic Checklist:
1. Power supply connected and switched on?
2. Wiring correct? DIN → GPIO5, GND → GND, 5V → 5V
3. LED polarity correct? (some have polarity marking)
4. NUM_LEDS value correct in code?
5. Level shifter working? (if used)
```

**Test with Example**
```cpp
// Add this to ESP32 code
void setup() {
  strip.begin();
  strip.show();
  // Turn on first LED red
  strip.setPixelColor(0, strip.Color(255, 0, 0));
  strip.show();
}
```

**Problem: Only some LEDs light up**

```
Solutions:
1. Reduce NUM_LEDS value (you may have fewer LEDs)
2. Check data continuity along strip
3. Some LEDs might be damaged (common in cheap strips)
4. Increase power supply capacity
```

**Problem: LEDs show wrong colors (red as blue)**

```
Solutions:
1. WS2812B are GRB, not RGB
   - If colors inverted: modify strip.Color() call
   - Replace: strip.Color(R,G,B) with strip.Color(G,R,B)
2. Update strip initialization if not GRB:
   - NEO_RGB instead of NEO_GRB
3. Bad strip: Try different strip batch
```

### Software Connection Issues

**Problem: Python crashes on startup**

```
Solution: Check Python Version
python --version
# Should be 3.8 or higher

# Reinstall dependencies
pip install --upgrade PyQt5 opencv-python pyserial
```

**Problem: "ImportError: No module named 'PyQt5'"**

```
Solution: Install PyQt5
pip install PyQt5 PyQt5-sip
```

**Problem: "ImportError: No module named 'cv2'"**

```
Solution: Install OpenCV
pip install opencv-python
```

**Problem: Application freezes**

```
Solutions:
1. Close other programs
2. Reduce update interval (20-30ms)
3. Use smaller capture region
4. Disable preview temporarily
5. Check CPU usage (Task Manager)
```

### Color Detection Issues

**Problem: Wrong colors detected**

```
Solutions:
1. Increase "Top Colors" value (2-3)
2. Adjust saturation slider (1.0-1.5)
3. Increase smoothing to filter noise
4. Use smaller capture region (focus area)
5. Adjust brightness
```

**Problem: Very slow color updates**

```
Optimization:
1. Reduce update interval (lower number = faster)
2. Use custom capture region
3. Reduce preview size
4. Close browser/visual apps
5. Disable Windows Aero effects
```

**Problem: Preview black but LEDs working**

```
Solutions:
1. Windows may blocking screen capture
2. Try custom region instead of full screen
3. Check display scaling (change to 100%)
4. Run as administrator (if needed)
5. Update graphics drivers
```

### Serial Communication Issues

**Problem: Connection shows green but no LED response**

```
Diagnostic:
1. Open Arduino Serial Monitor
2. Check baud rate = 115200
3. Manually send color command: FF,FF,00,00
4. Do LEDs respond?
   - YES: Python app not sending data
   - NO: ESP32 firmware issue
```

**Problem: "Permission denied" on COM port**

```
Solutions:
1. Close Arduino IDE Serial Monitor
2. Close other serial applications
3. Restart Python app
4. Restart computer
5. Run Python as Administrator
```

## Performance Optimization

### CPU Usage Too High

**Monitor CPU**
```
Windows Task Manager:
- Ctrl+Shift+Esc
- Find python.exe
- Check CPU % and Memory usage
```

**Optimization Steps**
1. Increase update interval to 50-100ms
2. Use smaller capture region (e.g., 800x600)
3. Reduce "Top Colors" to 1
4. Disable preview display
5. Close background applications

### LED Flickering

**Causes & Fixes**
| Issue | Cause | Fix |
|-------|-------|-----|
| Rapid color changes | No smoothing | Increase smoothing to 50%+ |
| Power supply ripple | Insufficient PSU | Add 100µF capacitor across 5V/GND |
| Interference | Long unshielded wires | Add ferrite core to data line |
| Update rate | Too fast update | Increase update interval |

### Lag/Delay Issues

```
Latency Check:
1. Open red background
2. Note current color in app
3. Switch to blue
4. Count frames until LED changes
5. Should be <200ms with default settings

Optimization:
- Reduce update interval
- Use smaller capture region
- Disable smoothing
- Check USB connection (use USB 3.0)
```

## Advanced Testing

### Create Test Pattern

```python
# Add to main.py for testing
def test_colors():
    """Test sequence of colors"""
    colors = [
        (255, 0, 0),    # Red
        (0, 255, 0),    # Green
        (0, 0, 255),    # Blue
        (255, 255, 0),  # Yellow
        (255, 0, 255),  # Magenta
        (0, 255, 255),  # Cyan
        (255, 255, 255),# White
        (0, 0, 0),      # Off
    ]
    
    for r, g, b in colors:
        serial_comm.send_color(r, g, b)
        time.sleep(1)
```

### Benchmark Performance

```bash
# Monitor system performance
# Open Task Manager → Performance → Open Resource Monitor
python main.py
```

### Serial Monitor Debugging

```bash
# Test serial communication directly
python
>>> import serial
>>> s = serial.Serial('COM3', 115200)
>>> s.write(b'FF,FF,00,00\n')
>>> s.close()
```

## Testing Summary

Use this checklist for complete verification:

- [ ] ESP32 firmware uploads without errors
- [ ] Arduino Serial Monitor shows "RGB LED System Ready"
- [ ] Manual color commands work in Serial Monitor
- [ ] COM port detected and connected in Python app
- [ ] Screen preview displays correctly
- [ ] Color detection shows RGB values
- [ ] Smoothing creates smooth transitions
- [ ] Full sync with Start button works
- [ ] CPU usage acceptable (<30%)
- [ ] No lag or flickering (with smoothing enabled)

## Getting Help

If still having issues:

1. Collect diagnostic info:
   ```bash
   python --version
   pip show PyQt5
   pip show opencv-python
   pip show pyserial
   ```

2. Check Arduino Serial Monitor output
3. Try minimal test code
4. Search GitHub issues for similar problems
5. Post detailed error messages in logs

---

**Remember: Most issues are hardware-related. Verify all connections first!** ✓
