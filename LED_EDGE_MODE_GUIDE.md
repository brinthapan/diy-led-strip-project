# 4-Edge LED Mode Implementation ✨

## Overview

Your application now supports **4-Zone LED synchronization**! Instead of all LEDs displaying the same color, you can now control Top, Left, Right, and Bottom edges independently with colors captured from their respective screen regions.

---

## What Changed

### 1. **Python Application (main.py & main_demo.py)**

#### New GUI Controls:
```
🔌 LED Edge Mode (4-Zone)
├─ ☐ Enable 4-Edge Mode (checkbox)
├─ Top LEDs: [15]
├─ Left LEDs: [15]
├─ Right LEDs: [15]
├─ Bottom LEDs: [15]
└─ Total LEDs: 60
```

#### Color Detection:
- **Single Mode** (default): Captures dominant color from entire screen
- **4-Edge Mode**: Captures colors from 4 screen regions:
  - **Top:** Top 10% of screen → Top LED strip
  - **Left:** Left 10% of screen → Left LED strip
  - **Right:** Right 10% of screen → Right LED strip
  - **Bottom:** Bottom 10% of screen → Bottom LED strip

### 2. **Serial Protocol**

#### Single Color Mode (unchanged):
```
Format: FF,RR,GG,BB\n
Example: FF,FF,00,00\n (Red for all LEDs)
```

#### 4-Edge Mode (NEW):
```
Format: FE,TR,TG,TB,LR,LG,LB,RR,RG,RB,BR,BG,BB\n
        └─ Marker: FE (multi-edge)
        └─ Top RGB: TR,TG,TB
        └─ Left RGB: LR,LG,LB
        └─ Right RGB: RR,RG,RB
        └─ Bottom RGB: BR,BG,BB

Example: FE,FF,00,00,00,FF,00,00,00,FF,FF,FF,00\n
         (Top=Red, Left=Green, Right=Blue, Bottom=Yellow)
```

### 3. **ESP32 Firmware (ESP32_LED_Control.ino)**

The firmware now supports **both modes automatically**:

```cpp
// Variables for edge configuration
uint16_t ledTop = 15;
uint16_t ledLeft = 15;
uint16_t ledRight = 15;
uint16_t ledBottom = 15;

// Automatically detects protocol:
if (data.startsWith("FE")) {
    // 4-Edge Mode
    parseEdgeColors(data);
    updateEdgeLEDs();  // Assign colors to edge sections
}
else if (data.startsWith("FF")) {
    // Single Color Mode
    parseColor(data);
    updateLEDs();      // All LEDs same color
}
```

#### LED Assignment:
```
Physical LED Strip Layout:
┌─ LED 0-14 (Top Edge)     ─┐
│                            │
├─ LED 15-29 (Left Edge)  ┤  Total: 60 LEDs
│                            │
├─ LED 30-44 (Right Edge) ┤
│                            │
└─ LED 45-59 (Bottom Edge)  ─┘
```

---

## How to Use

### 1. **Test Without Hardware (main_demo.py)**

```bash
python main_demo.py
```

**Step 1:** Connect (Demo)
- Click "Refresh Ports"
- Select "DEMO_PORT_1"
- Click "Connect (Demo)"

**Step 2:** Enable 4-Edge Mode
- Check "☑ Enable 4-Edge Mode"
- Adjust LED counts:
  - Top: 15
  - Left: 15
  - Right: 15
  - Bottom: 15
  - Total: 60 ✓

**Step 3:** Start Sync
- Click "Start Sync"
- Open colored images/videos
- Watch console output showing 4 edge colors:
  ```
  [LED] 4-Edge Mode:
    🔝 Top:    RGB(255, 0, 0) #FF0000
    ◀ Left:    RGB(0, 255, 0) #00FF00
    ▶ Right:   RGB(0, 0, 255) #0000FF
    🔽 Bottom: RGB(255, 255, 0) #FFFF00
  ```

### 2. **Real Hardware (main.py)**

```bash
python main.py
```

**Step 1:** Upload Firmware
- Open Arduino IDE
- Load `ESP32_LED_Control.ino`
- Select Board: "ESP32"
- Select Port: Your ESP32 COM port
- Upload

**Step 2:** Connect Hardware
- Open application
- Select COM port where ESP32 is connected
- Click "Connect"

**Step 3:** Enable 4-Edge Mode
- Check "☑ Enable 4-Edge Mode"
- Set LED counts to match your physical layout
- Click "Start Sync"
- Watch LEDs sync to your screen!

---

## Configuration Examples

### Setup 1: Monitor Bias Lighting (60 LEDs)
```
Layout:
  ┌─── Top: 15 LEDs ───┐
  │                      │
  15    [MONITOR]    15   ← Left & Right
  │                      │
  └─── Bottom: 15 LEDs ──┘

Config:
  Top:    15
  Left:   15
  Right:  15
  Bottom: 15
  Total:  60 ✓
```

### Setup 2: TV Background (120 LEDs)
```
Layout:
  ┌──── Top: 30 LEDs ────┐
  │                        │
  30    [BIG TV]      30   ← Left & Right
  │                        │
  └──── Bottom: 30 LEDs ───┘

Config:
  Top:    30
  Left:   30
  Right:  30
  Bottom: 30
  Total:  120 ✓
```

### Setup 3: Custom Layout (75 LEDs)
```
Layout:
  ┌─── Top: 20 LEDs ───┐
  │                      │
  15   [SCREEN]    20   ← Left: 15, Right: 20
  │                      │
  └─── Bottom: 20 LEDs ──┘

Config:
  Top:    20
  Left:   15
  Right:  20
  Bottom: 20
  Total:  75 ✓
```

---

## Troubleshooting

### Issue: "Colors not matching screen regions"
**Solution:**
1. Increase "Saturation" slider (1.0 → 1.5)
2. Adjust "Brightness" to 200-255
3. Enable smoothing to reduce flicker

### Issue: "One edge is wrong color"
**Possible causes:**
- LED count mismatch (total doesn't equal NUM_LEDS in firmware)
- Edge region overlapping with window borders
- Try adjusting smoothing values

### Issue: "LEDs flickering between modes"
**Solution:**
- Disable 4-Edge Mode checkbox
- Verify connection
- Re-enable 4-Edge Mode
- Increase smoothing to 50-70%

---

## Technical Details

### Screen Region Capture
```python
edge_height = max(60, height // 10)  # Top 10% of screen
edge_width = max(80, width // 10)    # Left/Right 10% of screen

Top:    frame[0:edge_height, :]              # Full width, top 10%
Bottom: frame[h-edge_height:h, :]            # Full width, bottom 10%
Left:   frame[:, 0:edge_width]               # Full height, left 10%
Right:  frame[:, w-edge_width:w]             # Full height, right 10%
```

### Color Processing for Each Edge
1. Capture pixels from edge region
2. Extract dominant color using K-means clustering
3. Apply smoothing (if enabled)
4. Apply brightness/saturation adjustments
5. Send to ESP32

### Serial Communication
- **Baud Rate:** 115200
- **Data Format:** HEX encoded RGB values
- **Protocol Marker:** FE (4-edge) or FF (single)
- **Terminator:** Newline character \n

---

## Features

✅ **Independent Edge Control**
- Each edge responds to its screen region
- Real-time color detection per edge

✅ **Backward Compatible**
- Single color mode still works
- Automatic protocol detection (FF or FE)

✅ **Fully Configurable**
- Adjust LED count per edge
- Support 1-100 LEDs per edge
- Total up to 400+ LEDs

✅ **Demo Mode Support**
- Test without hardware
- Console output shows all 4 edge colors
- Identical functionality to real hardware

✅ **Advanced Processing**
- Per-edge smoothing
- Per-edge brightness adjustment
- Per-edge saturation control
- Applies to all 4 edges simultaneously

---

## Future Enhancements

Possible extensions:
- 🎯 Custom edge region sizing
- 🎯 LED animation effects per edge
- 🎯 Dynamic LED count adjustment
- 🎯 Multiple zones (8+ zones)
- 🎯 JSON configuration files
- 🎯 Preset configurations

---

## Files Modified

### Python
- ✅ `main.py` - Added 4-edge mode support
- ✅ `main_demo.py` - Added 4-edge demo mode

### Firmware
- ✅ `ESP32_LED_Control.ino` - Updated to support both protocols
- ✅ `ESP32_LED_Control_MultiEdge.ino` - Alternative version

---

## Next Steps

1. **Test Demo Version**
   ```bash
   python main_demo.py
   ```
   - Enable 4-Edge Mode
   - Open colored videos/images
   - Watch console for color output

2. **Prepare Hardware**
   - Wire LED strip in 4 sections
   - Note LED counts per edge
   - Calculate total LED count

3. **Upload Firmware**
   - Open `ESP32_LED_Control.ino`
   - Update `NUM_LEDS` to total count
   - Update edge counts if different from default
   - Upload to ESP32

4. **Run Main Application**
   ```bash
   python main.py
   ```
   - Set correct LED counts
   - Enable 4-Edge Mode
   - Start Sync
   - Enjoy!

---

**Your DIY light project just got way more awesome!** 🚀

Questions? Check the documentation files or test with main_demo.py first!
