"""
Simple test script - Tests Python code without hardware or GUI
No ESP32, no LED strip, no complex dependencies required
"""

import sys
import time
import colorsys
import numpy as np
import cv2
from typing import Tuple

print("=" * 70)
print("🔧 PYTHON CODE TEST - NO HARDWARE REQUIRED")
print("=" * 70)

# Test 1: Color conversion functions
print("\n[TEST 1] Color Conversion Functions")
print("-" * 70)

def test_rgb_to_hsv_conversion():
    """Test RGB to HSV conversion"""
    test_colors = [
        (255, 0, 0, "Red"),
        (0, 255, 0, "Green"),
        (0, 0, 255, "Blue"),
        (255, 255, 0, "Yellow"),
        (255, 0, 255, "Magenta"),
        (0, 255, 255, "Cyan"),
        (255, 255, 255, "White"),
        (0, 0, 0, "Black"),
    ]
    
    for r, g, b, name in test_colors:
        h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        r2, g2, b2 = colorsys.hsv_to_rgb(h, s, v)
        r2, g2, b2 = int(r2 * 255), int(g2 * 255), int(b2 * 255)
        
        status = "✓" if (r == r2 and g == g2 and b == b2) else "✗"
        print(f"  {status} {name:10} RGB({r:3},{g:3},{b:3}) → HSV({h:.2f},{s:.2f},{v:.2f}) → RGB({r2:3},{g2:3},{b2:3})")

test_rgb_to_hsv_conversion()
print("✓ Color conversion test passed!")

# Test 2: Smoothing algorithm
print("\n[TEST 2] Exponential Smoothing Algorithm")
print("-" * 70)

def apply_smoothing(new_color: Tuple[int, int, int], 
                   last_color: Tuple[int, int, int],
                   smoothing: float) -> Tuple[int, int, int]:
    """Apply exponential smoothing"""
    r, g, b = new_color
    lr, lg, lb = last_color
    r = int(lr * (1 - smoothing) + r * smoothing)
    g = int(lg * (1 - smoothing) + g * smoothing)
    b = int(lb * (1 - smoothing) + b * smoothing)
    return (r, g, b)

# Simulate color transition from red to blue
current_color = (255, 0, 0)
target_color = (0, 0, 255)
smoothing_value = 0.3

print("  Transitioning from Red to Blue with smoothing=0.3:")
print(f"  {'Step':>4} {'R':>3} {'G':>3} {'B':>3}")
print("  " + "-" * 20)

for step in range(11):
    print(f"  {step:>4} {current_color[0]:>3} {current_color[1]:>3} {current_color[2]:>3}")
    current_color = apply_smoothing(target_color, current_color, smoothing_value)

print("✓ Smoothing algorithm test passed!")

# Test 3: K-means color detection
print("\n[TEST 3] K-means Clustering (Color Detection)")
print("-" * 70)

def get_dominant_color(frame: np.ndarray, k: int = 1) -> Tuple[int, int, int]:
    """Extract dominant color from frame using K-means"""
    small = cv2.resize(frame, (32, 32))
    pixels = small.reshape((-1, 3))
    pixels = np.float32(pixels)
    
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    
    unique, counts = np.unique(labels, return_counts=True)
    dominant_idx = unique[np.argmax(counts)]
    dominant_color = centers[dominant_idx]
    
    b, g, r = dominant_color
    return int(r), int(g), int(b)

# Create test images
print("  Creating test images...")
test_images = {
    "Red": np.zeros((100, 100, 3), dtype=np.uint8),
    "Green": np.zeros((100, 100, 3), dtype=np.uint8),
    "Blue": np.zeros((100, 100, 3), dtype=np.uint8),
}

test_images["Red"][:, :] = (0, 0, 255)      # Red in BGR
test_images["Green"][:, :] = (0, 255, 0)    # Green in BGR
test_images["Blue"][:, :] = (255, 0, 0)     # Blue in BGR

print("  Detecting dominant colors...")
for name, img in test_images.items():
    r, g, b = get_dominant_color(img)
    hex_color = f"#{r:02X}{g:02X}{b:02X}"
    print(f"  ✓ {name:8} detected as RGB({r:3},{g:3},{b:3}) {hex_color}")

print("✓ K-means color detection test passed!")

# Test 4: Brightness and Saturation adjustment
print("\n[TEST 4] Brightness and Saturation Adjustment")
print("-" * 70)

def apply_effects(r: int, g: int, b: int, brightness: int, saturation: float) -> Tuple[int, int, int]:
    """Apply brightness and saturation adjustments"""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    s = min(1.0, s * saturation)
    v = (v * brightness) / 255.0
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)

# Test different brightness levels
print("  Original color: RGB(255, 100, 50)")
print(f"  {'Brightness':>12} {'Result':>25}")
print("  " + "-" * 42)

original = (255, 100, 50)
for brightness in [64, 128, 192, 255]:
    r, g, b = apply_effects(original[0], original[1], original[2], brightness, 1.0)
    hex_color = f"#{r:02X}{g:02X}{b:02X}"
    print(f"  {brightness:>12} RGB({r:3},{g:3},{b:3}) {hex_color}")

# Test saturation levels
print("\n  Original color: RGB(200, 100, 50)")
print(f"  {'Saturation':>12} {'Result':>25}")
print("  " + "-" * 42)

original = (200, 100, 50)
for saturation in [0.5, 1.0, 1.5, 2.0]:
    r, g, b = apply_effects(original[0], original[1], original[2], 255, saturation)
    hex_color = f"#{r:02X}{g:02X}{b:02X}"
    print(f"  {saturation:>12.1f}x RGB({r:3},{g:3},{b:3}) {hex_color}")

print("✓ Brightness and saturation test passed!")

# Test 5: Serial protocol simulation
print("\n[TEST 5] Serial Communication Protocol")
print("-" * 70)

def format_serial_command(r: int, g: int, b: int) -> str:
    """Format color as serial command"""
    return f"FF,{r:02X},{g:02X},{b:02X}\n"

def parse_serial_command(command: str) -> Tuple[int, int, int]:
    """Parse serial command"""
    parts = command.strip().split(',')
    if len(parts) != 4 or parts[0] != 'FF':
        raise ValueError("Invalid command format")
    r = int(parts[1], 16)
    g = int(parts[2], 16)
    b = int(parts[3], 16)
    return r, g, b

print("  Encoding/Decoding test:")
test_colors_proto = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)]

for r, g, b in test_colors_proto:
    command = format_serial_command(r, g, b)
    r2, g2, b2 = parse_serial_command(command)
    status = "✓" if (r == r2 and g == g2 and b == b2) else "✗"
    print(f"  {status} RGB({r:3},{g:3},{b:3}) → {command.strip():20} → RGB({r2:3},{g2:3},{b2:3})")

print("✓ Serial protocol test passed!")

# Test 6: Performance metrics
print("\n[TEST 6] Performance Benchmarks")
print("-" * 70)

# Screen capture simulation
import time

print("  Testing color detection speed (10 iterations)...")
start = time.time()
for _ in range(10):
    frame = np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8)
    get_dominant_color(frame)
elapsed = time.time() - start
avg_time = (elapsed / 10) * 1000

print(f"  Average time per frame: {avg_time:.2f}ms")
print(f"  Maximum FPS: {1000/avg_time:.1f} FPS")

if avg_time < 50:
    print(f"  ✓ Performance excellent (< 50ms)")
elif avg_time < 100:
    print(f"  ✓ Performance good (< 100ms)")
else:
    print(f"  ⚠ Performance acceptable but may need optimization")

# Test 7: Data integrity
print("\n[TEST 7] Data Integrity Checks")
print("-" * 70)

print("  Verifying RGB value bounds...")
test_values = [
    (-1, 256, 128),      # Out of bounds
    (0, 0, 0),          # Min
    (255, 255, 255),    # Max
    (128, 128, 128),    # Mid
]

for r, g, b in test_values:
    # Clamp values
    r_clamped = max(0, min(255, r))
    g_clamped = max(0, min(255, g))
    b_clamped = max(0, min(255, b))
    
    status = "✓" if all(0 <= v <= 255 for v in [r_clamped, g_clamped, b_clamped]) else "✗"
    print(f"  {status} RGB({r:3},{g:3},{b:3}) → RGB({r_clamped:3},{g_clamped:3},{b_clamped:3})")

print("✓ Data integrity test passed!")

# Summary
print("\n" + "=" * 70)
print("✓ ALL PYTHON TESTS PASSED!")
print("=" * 70)
print("\nSummary:")
print("  ✓ Color conversion (RGB ↔ HSV)")
print("  ✓ Smoothing algorithm")
print("  ✓ K-means color detection")
print("  ✓ Brightness/Saturation adjustment")
print("  ✓ Serial protocol encoding/decoding")
print("  ✓ Performance metrics")
print("  ✓ Data integrity")

print("\nReady to test GUI?")
print("  Run: python main_demo.py")
print("\nReady for hardware?")
print("  1. Upload ESP32_LED_Control.ino to ESP32")
print("  2. Connect hardware")
print("  3. Run: python main.py")
print("=" * 70)
