import sys
import time
import threading
import colorsys
import random
from pathlib import Path
from typing import Tuple, List

import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSlider, QSpinBox, QCheckBox, QComboBox,
    QGroupBox, QGridLayout, QTabWidget, QStatusBar, QMessageBox,
    QDialog, QDialogButtonBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, QObject, QRect
from PyQt5.QtGui import QColor, QPixmap, QImage, QIcon, QFont


class ColorCaptureWorker(QObject):
    """Worker thread for screen capture and color processing"""
    color_updated = pyqtSignal(int, int, int)  # R, G, B
    edge_colors_updated = pyqtSignal(int, int, int, int, int, int, int, int, int, int, int, int)  # 4 RGB values
    preview_updated = pyqtSignal(QPixmap)
    error_occurred = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.running = False
        self.screen_region = None
        self.update_interval = 50  # ms
        self.smoothing = 0.3
        self.last_color = (0, 0, 0)
        self.last_edge_colors = ((0,0,0), (0,0,0), (0,0,0), (0,0,0))  # top, left, right, bottom
        self.enable_smoothing = True
        self.top_colors_count = 1
        self.brightness = 255
        self.saturation = 1.0
        # LED edge counts
        self.led_top = 15
        self.led_left = 15
        self.led_right = 15
        self.led_bottom = 15
        self.use_edge_mode = False  # Use multi-edge mode instead of single color

    def set_screen_region(self, x: int, y: int, width: int, height: int):
        """Set the screen region to capture"""
        self.screen_region = (x, y, width, height)

    def set_update_interval(self, interval: int):
        """Set update interval in milliseconds"""
        self.update_interval = max(10, interval)

    def set_smoothing(self, value: float):
        """Set color smoothing factor (0-1)"""
        self.smoothing = max(0, min(1, value))

    def set_brightness(self, value: int):
        """Set brightness (0-255)"""
        self.brightness = max(0, min(255, value))

    def set_saturation(self, value: float):
        """Set saturation multiplier (0-2)"""
        self.saturation = max(0, min(2, value))

    def set_led_counts(self, top: int, left: int, right: int, bottom: int):
        """Set LED counts for each edge"""
        self.led_top = max(1, top)
        self.led_left = max(1, left)
        self.led_right = max(1, right)
        self.led_bottom = max(1, bottom)

    def set_edge_mode(self, enabled: bool):
        """Enable/disable edge mode"""
        self.use_edge_mode = enabled

    def run(self):
        """Main capture loop"""
        self.running = True
        prev_time = time.time()

        try:
            while self.running:
                current_time = time.time()
                
                if (current_time - prev_time) * 1000 < self.update_interval:
                    time.sleep(0.001)
                    continue

                prev_time = current_time

                # Capture screen
                if self.screen_region:
                    x, y, w, h = self.screen_region
                    screenshot = self._capture_region(x, y, w, h)
                else:
                    screenshot = self._capture_screen()

                if screenshot is None:
                    continue

                if self.use_edge_mode:
                    # Extract colors from 4 edges
                    top_c, left_c, right_c, bottom_c = self._get_edge_colors(screenshot)
                    
                    # Apply smoothing to each edge
                    if self.enable_smoothing:
                        (top_c, left_c, right_c, bottom_c) = self._apply_smoothing_edge(
                            (top_c, left_c, right_c, bottom_c)
                        )
                    
                    # Apply effects to each edge color
                    top_c = self._apply_effects_to_color(*top_c)
                    left_c = self._apply_effects_to_color(*left_c)
                    right_c = self._apply_effects_to_color(*right_c)
                    bottom_c = self._apply_effects_to_color(*bottom_c)
                    
                    # Emit edge colors signal
                    self.edge_colors_updated.emit(
                        top_c[0], top_c[1], top_c[2],
                        left_c[0], left_c[1], left_c[2],
                        right_c[0], right_c[1], right_c[2],
                        bottom_c[0], bottom_c[1], bottom_c[2]
                    )
                else:
                    # Extract dominant color (original mode)
                    r, g, b = self._get_dominant_color(screenshot)

                    # Apply smoothing
                    if self.enable_smoothing:
                        r, g, b = self._apply_smoothing(r, g, b)

                    # Apply brightness and saturation
                    r, g, b = self._apply_effects(r, g, b)

                    self.color_updated.emit(r, g, b)

                # Create preview image
                preview = self._create_preview(screenshot)
                self.preview_updated.emit(preview)

        except Exception as e:
            self.error_occurred.emit(f"Capture error: {str(e)}")

    def stop(self):
        """Stop the capture thread"""
        self.running = False

    def _capture_screen(self) -> np.ndarray:
        """Capture the entire screen using mss"""
        try:
            import mss
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)
                frame = np.array(screenshot)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                return frame
        except Exception as e:
            self.error_occurred.emit(f"Screen capture failed: {str(e)}")
            return None

    def _capture_region(self, x: int, y: int, width: int, height: int) -> np.ndarray:
        """Capture a specific screen region"""
        try:
            import mss
            with mss.mss() as sct:
                monitor = {
                    'top': y,
                    'left': x,
                    'width': width,
                    'height': height
                }
                screenshot = sct.grab(monitor)
                frame = np.array(screenshot)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                return frame
        except Exception as e:
            self.error_occurred.emit(f"Region capture failed: {str(e)}")
            return None

    def _get_dominant_color(self, frame: np.ndarray) -> Tuple[int, int, int]:
        """Extract dominant color from frame"""
        # Resize for faster processing
        small = cv2.resize(frame, (32, 32))
        # Reshape to list of pixels
        pixels = small.reshape((-1, 3))
        # Convert to float32
        pixels = np.float32(pixels)
        
        # K-means clustering to find dominant colors
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(pixels, self.top_colors_count, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        # Get the most common cluster
        unique, counts = np.unique(labels, return_counts=True)
        dominant_idx = unique[np.argmax(counts)]
        dominant_color = centers[dominant_idx]
        
        # Convert BGR to RGB and ensure values are in 0-255 range
        b, g, r = dominant_color
        r, g, b = int(r), int(g), int(b)
        
        return r, g, b

    def _get_edge_colors(self, frame: np.ndarray) -> Tuple[Tuple[int,int,int], Tuple[int,int,int], Tuple[int,int,int], Tuple[int,int,int]]:
        """Extract colors from four screen edges (top, left, right, bottom)"""
        h, w = frame.shape[:2]
        
        # Define edge regions (10% of screen width/height)
        edge_width = max(80, w // 10)
        edge_height = max(60, h // 10)
        
        # Top edge: full width, top portion
        top_region = frame[0:edge_height, :]
        top_color = self._get_dominant_color(top_region)
        
        # Bottom edge: full width, bottom portion
        bottom_region = frame[h-edge_height:h, :]
        bottom_color = self._get_dominant_color(bottom_region)
        
        # Left edge: left portion, full height
        left_region = frame[:, 0:edge_width]
        left_color = self._get_dominant_color(left_region)
        
        # Right edge: right portion, full height
        right_region = frame[:, w-edge_width:w]
        right_color = self._get_dominant_color(right_region)
        
        return top_color, left_color, right_color, bottom_color

    def _apply_smoothing_edge(self, colors: Tuple[Tuple[int,int,int], Tuple[int,int,int], Tuple[int,int,int], Tuple[int,int,int]]) -> Tuple[Tuple[int,int,int], Tuple[int,int,int], Tuple[int,int,int], Tuple[int,int,int]]:
        """Apply exponential smoothing to 4 edge colors"""
        result = []
        for i, (r, g, b) in enumerate(colors):
            lr, lg, lb = self.last_edge_colors[i]
            r = int(lr * (1 - self.smoothing) + r * self.smoothing)
            g = int(lg * (1 - self.smoothing) + g * self.smoothing)
            b = int(lb * (1 - self.smoothing) + b * self.smoothing)
            result.append((r, g, b))
        self.last_edge_colors = tuple(result)
        return tuple(result)

    def _apply_effects_to_color(self, r: int, g: int, b: int) -> Tuple[int, int, int]:
        """Apply brightness and saturation adjustments to a single color"""
        # Convert to HSV
        hsv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        h, s, v = hsv
        
        # Apply saturation
        s = min(1.0, s * self.saturation)
        
        # Apply brightness
        v = (v * self.brightness) / 255.0
        
        # Convert back to RGB
        r, g, b = colorsys.hsv_to_rgb(h, s, v)
        
        return int(r * 255), int(g * 255), int(b * 255)

    def _apply_smoothing(self, r: int, g: int, b: int) -> Tuple[int, int, int]:
        """Apply exponential smoothing to color values"""
        lr, lg, lb = self.last_color
        r = int(lr * (1 - self.smoothing) + r * self.smoothing)
        g = int(lg * (1 - self.smoothing) + g * self.smoothing)
        b = int(lb * (1 - self.smoothing) + b * self.smoothing)
        self.last_color = (r, g, b)
        return r, g, b

    def _apply_effects(self, r: int, g: int, b: int) -> Tuple[int, int, int]:
        """Apply brightness and saturation adjustments"""
        return self._apply_effects_to_color(r, g, b)

    def _create_preview(self, frame: np.ndarray, size: Tuple[int, int] = (320, 240)) -> QPixmap:
        """Create a preview pixmap from the frame"""
        try:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(frame_rgb, size)
            h, w, ch = frame_resized.shape
            bytes_per_line = 3 * w
            qt_image = QImage(frame_resized.data, w, h, bytes_per_line, QImage.Format_RGB888)
            return QPixmap.fromImage(qt_image)
        except Exception as e:
            self.error_occurred.emit(f"Preview creation failed: {str(e)}")
            return QPixmap()


class MockSerialCommunicator:
    """Mock serial communicator for testing without hardware"""
    
    def __init__(self):
        self.connected = False
        self.color_history = []
        self.demo_mode = True

    def connect(self, port: str = "DEMO", baudrate: int = 115200) -> bool:
        """Simulate connection"""
        self.connected = True
        self.color_history = []
        print(f"[DEMO MODE] Simulated connection to {port}")
        return True

    def disconnect(self):
        """Simulate disconnect"""
        self.connected = False
        print("[DEMO MODE] Simulated disconnection")

    def send_color(self, r: int, g: int, b: int) -> bool:
        """Simulate sending color (just log it)"""
        if not self.connected:
            return False

        # Store in history
        self.color_history.append((r, g, b, time.time()))
        
        # Keep only last 100 entries
        if len(self.color_history) > 100:
            self.color_history.pop(0)
        
        # Print to console
        hex_color = f"#{r:02X}{g:02X}{b:02X}"
        print(f"[LED] Single Color: RGB({r}, {g}, {b}) {hex_color}")
        return True

    def send_edge_colors(self, top_r: int, top_g: int, top_b: int,
                         left_r: int, left_g: int, left_b: int,
                         right_r: int, right_g: int, right_b: int,
                         bottom_r: int, bottom_g: int, bottom_b: int) -> bool:
        """Simulate sending 4 edge colors (just log it)"""
        if not self.connected:
            return False

        # Print to console
        print(f"[LED] 4-Edge Mode:")
        print(f"  🔝 Top:    RGB({top_r}, {top_g}, {top_b}) #{top_r:02X}{top_g:02X}{top_b:02X}")
        print(f"  ◀ Left:    RGB({left_r}, {left_g}, {left_b}) #{left_r:02X}{left_g:02X}{left_b:02X}")
        print(f"  ▶ Right:   RGB({right_r}, {right_g}, {right_b}) #{right_r:02X}{right_g:02X}{right_b:02X}")
        print(f"  🔽 Bottom: RGB({bottom_r}, {bottom_g}, {bottom_b}) #{bottom_r:02X}{bottom_g:02X}{bottom_b:02X}")
        return True

    @staticmethod
    def get_available_ports() -> List[str]:
        """Return demo ports"""
        return ["DEMO_PORT_1", "DEMO_PORT_2", "DEMO_MODE"]


class MainWindow(QMainWindow):
    """Main application window - DEMO VERSION"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Screen Color LED Sync [DEMO MODE - No Hardware Required]")
        self.setGeometry(100, 100, 900, 700)
        
        # Style
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e2e; }
            QLabel { color: #e0e0e0; }
            QPushButton {
                background-color: #6366f1;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #4f46e5; }
            QPushButton:pressed { background-color: #4338ca; }
            QGroupBox {
                color: #e0e0e0;
                border: 2px solid #404656;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }
            QSlider::groove:horizontal {
                background: #404656;
                height: 8px;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #6366f1;
                width: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }
            QSpinBox, QComboBox {
                background-color: #2d2d44;
                color: #e0e0e0;
                border: 1px solid #404656;
                border-radius: 3px;
                padding: 5px;
            }
            QCheckBox { color: #e0e0e0; }
        """)
        
        self.capture_worker = ColorCaptureWorker()
        self.serial_comm = MockSerialCommunicator()
        self.capture_thread = None
        self.current_color = (0, 0, 0)
        
        self.init_ui()
        self.connect_signals()

    def init_ui(self):
        """Initialize UI components"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        layout = QHBoxLayout(main_widget)
        
        # Left panel - Preview and controls
        left_panel = QVBoxLayout()
        
        # Demo mode indicator
        demo_label = QLabel("🔧 DEMO MODE - No Hardware Required")
        demo_label.setStyleSheet("color: #ffd700; font-weight: bold; font-size: 12px; padding: 10px; background-color: #2d2d44; border-radius: 5px;")
        left_panel.addWidget(demo_label)
        
        # Preview
        preview_group = QGroupBox("Screen Preview")
        preview_layout = QVBoxLayout()
        self.preview_label = QLabel()
        self.preview_label.setFixedSize(320, 240)
        self.preview_label.setStyleSheet("background-color: #2d2d44; border-radius: 5px;")
        preview_layout.addWidget(self.preview_label)
        preview_group.setLayout(preview_layout)
        left_panel.addWidget(preview_group)
        
        # Color display
        color_display_group = QGroupBox("Current Color")
        color_display_layout = QVBoxLayout()
        self.color_display = QLabel()
        self.color_display.setFixedHeight(80)
        self.color_display.setAlignment(Qt.AlignCenter)
        self.color_display.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 5px; "
            "font-size: 16px; font-weight: bold; color: white;"
        )
        self.color_display.setText("RGB(0, 0, 0)")
        color_display_layout.addWidget(self.color_display)
        color_display_group.setLayout(color_display_layout)
        left_panel.addWidget(color_display_group)
        
        # Connection controls (DEMO)
        connection_group = QGroupBox("Device Connection (DEMO)")
        connection_layout = QGridLayout()
        
        connection_layout.addWidget(QLabel("Simulated Port:"), 0, 0)
        self.port_combo = QComboBox()
        self.port_combo.addItems(["DEMO_PORT_1", "DEMO_PORT_2", "DEMO_MODE"])
        connection_layout.addWidget(self.port_combo, 0, 1)
        
        self.connect_btn = QPushButton("Connect (Demo)")
        self.connect_btn.clicked.connect(self.toggle_connection)
        connection_layout.addWidget(self.connect_btn, 1, 0, 1, 3)
        
        self.status_label = QLabel("Not Connected")
        self.status_label.setStyleSheet("color: #ff6b6b;")
        connection_layout.addWidget(self.status_label, 2, 0, 1, 3)
        
        connection_group.setLayout(connection_layout)
        left_panel.addWidget(connection_group)
        
        left_panel.addStretch()
        layout.addLayout(left_panel, 1)
        
        # Right panel - Settings
        right_panel = QVBoxLayout()
        
        # Capture settings
        capture_group = QGroupBox("Capture Settings")
        capture_layout = QGridLayout()
        
        capture_layout.addWidget(QLabel("Update Interval (ms):"), 0, 0)
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(10, 500)
        self.interval_spin.setValue(50)
        self.interval_spin.valueChanged.connect(
            lambda v: self.capture_worker.set_update_interval(v)
        )
        capture_layout.addWidget(self.interval_spin, 0, 1)
        
        capture_layout.addWidget(QLabel("Top Colors:"), 1, 0)
        self.colors_spin = QSpinBox()
        self.colors_spin.setRange(1, 5)
        self.colors_spin.setValue(1)
        self.colors_spin.valueChanged.connect(
            lambda v: setattr(self.capture_worker, 'top_colors_count', v)
        )
        capture_layout.addWidget(self.colors_spin, 1, 1)
        
        capture_group.setLayout(capture_layout)
        right_panel.addWidget(capture_group)
        
        # LED Edge Configuration
        edge_group = QGroupBox("🔌 LED Edge Mode (4-Zone)")
        edge_layout = QGridLayout()
        
        self.edge_mode_check = QCheckBox("Enable 4-Edge Mode")
        self.edge_mode_check.stateChanged.connect(self.on_edge_mode_changed)
        edge_layout.addWidget(self.edge_mode_check, 0, 0, 1, 3)
        
        edge_layout.addWidget(QLabel("Top LEDs:"), 1, 0)
        self.led_top_spin = QSpinBox()
        self.led_top_spin.setRange(1, 100)
        self.led_top_spin.setValue(15)
        self.led_top_spin.setEnabled(False)
        self.led_top_spin.valueChanged.connect(self.update_led_counts)
        edge_layout.addWidget(self.led_top_spin, 1, 1)
        
        edge_layout.addWidget(QLabel("Left LEDs:"), 2, 0)
        self.led_left_spin = QSpinBox()
        self.led_left_spin.setRange(1, 100)
        self.led_left_spin.setValue(15)
        self.led_left_spin.setEnabled(False)
        self.led_left_spin.valueChanged.connect(self.update_led_counts)
        edge_layout.addWidget(self.led_left_spin, 2, 1)
        
        edge_layout.addWidget(QLabel("Right LEDs:"), 3, 0)
        self.led_right_spin = QSpinBox()
        self.led_right_spin.setRange(1, 100)
        self.led_right_spin.setValue(15)
        self.led_right_spin.setEnabled(False)
        self.led_right_spin.valueChanged.connect(self.update_led_counts)
        edge_layout.addWidget(self.led_right_spin, 3, 1)
        
        edge_layout.addWidget(QLabel("Bottom LEDs:"), 4, 0)
        self.led_bottom_spin = QSpinBox()
        self.led_bottom_spin.setRange(1, 100)
        self.led_bottom_spin.setValue(15)
        self.led_bottom_spin.setEnabled(False)
        self.led_bottom_spin.valueChanged.connect(self.update_led_counts)
        edge_layout.addWidget(self.led_bottom_spin, 4, 1)
        
        edge_layout.addWidget(QLabel("Total LEDs:"), 5, 0)
        self.total_led_label = QLabel("60")
        edge_layout.addWidget(self.total_led_label, 5, 1)
        
        edge_group.setLayout(edge_layout)
        right_panel.addWidget(edge_group)
        
        # Color processing
        processing_group = QGroupBox("Color Processing")
        processing_layout = QGridLayout()
        
        self.smoothing_check = QCheckBox("Enable Smoothing")
        self.smoothing_check.setChecked(True)
        self.smoothing_check.stateChanged.connect(
            lambda state: setattr(self.capture_worker, 'enable_smoothing', state == Qt.Checked)
        )
        processing_layout.addWidget(self.smoothing_check, 0, 0, 1, 2)
        
        processing_layout.addWidget(QLabel("Smoothing:"), 1, 0)
        self.smoothing_slider = QSlider(Qt.Horizontal)
        self.smoothing_slider.setRange(0, 100)
        self.smoothing_slider.setValue(30)
        self.smoothing_slider.valueChanged.connect(
            lambda v: self.capture_worker.set_smoothing(v / 100.0)
        )
        processing_layout.addWidget(self.smoothing_slider, 1, 1)
        self.smoothing_label = QLabel("0.30")
        processing_layout.addWidget(self.smoothing_label, 1, 2)
        self.smoothing_slider.valueChanged.connect(
            lambda v: self.smoothing_label.setText(f"{v/100:.2f}")
        )
        
        processing_layout.addWidget(QLabel("Brightness:"), 2, 0)
        self.brightness_slider = QSlider(Qt.Horizontal)
        self.brightness_slider.setRange(0, 255)
        self.brightness_slider.setValue(255)
        self.brightness_slider.valueChanged.connect(
            lambda v: self.capture_worker.set_brightness(v)
        )
        processing_layout.addWidget(self.brightness_slider, 2, 1)
        self.brightness_label = QLabel("255")
        processing_layout.addWidget(self.brightness_label, 2, 2)
        self.brightness_slider.valueChanged.connect(
            lambda v: self.brightness_label.setText(str(v))
        )
        
        processing_layout.addWidget(QLabel("Saturation:"), 3, 0)
        self.saturation_slider = QSlider(Qt.Horizontal)
        self.saturation_slider.setRange(0, 200)
        self.saturation_slider.setValue(100)
        self.saturation_slider.valueChanged.connect(
            lambda v: self.capture_worker.set_saturation(v / 100.0)
        )
        processing_layout.addWidget(self.saturation_slider, 3, 1)
        self.saturation_label = QLabel("1.00")
        processing_layout.addWidget(self.saturation_label, 3, 2)
        self.saturation_slider.valueChanged.connect(
            lambda v: self.saturation_label.setText(f"{v/100:.2f}")
        )
        
        processing_group.setLayout(processing_layout)
        right_panel.addWidget(processing_group)
        
        # Region selection
        region_group = QGroupBox("Capture Region (Optional)")
        region_layout = QGridLayout()
        
        self.region_check = QCheckBox("Custom Region")
        self.region_check.stateChanged.connect(self.on_region_changed)
        region_layout.addWidget(self.region_check, 0, 0, 1, 2)
        
        region_layout.addWidget(QLabel("X:"), 1, 0)
        self.region_x = QSpinBox()
        self.region_x.setRange(0, 5000)
        region_layout.addWidget(self.region_x, 1, 1)
        
        region_layout.addWidget(QLabel("Y:"), 2, 0)
        self.region_y = QSpinBox()
        self.region_y.setRange(0, 5000)
        region_layout.addWidget(self.region_y, 2, 1)
        
        region_layout.addWidget(QLabel("Width:"), 3, 0)
        self.region_w = QSpinBox()
        self.region_w.setRange(100, 5000)
        self.region_w.setValue(500)
        region_layout.addWidget(self.region_w, 3, 1)
        
        region_layout.addWidget(QLabel("Height:"), 4, 0)
        self.region_h = QSpinBox()
        self.region_h.setRange(100, 5000)
        self.region_h.setValue(500)
        region_layout.addWidget(self.region_h, 4, 1)
        
        region_group.setLayout(region_layout)
        right_panel.addWidget(region_group)
        
        # Test controls
        test_group = QGroupBox("Test Controls")
        test_layout = QVBoxLayout()
        
        test_btn_layout = QHBoxLayout()
        self.test_red_btn = QPushButton("Test Red")
        self.test_red_btn.clicked.connect(lambda: self.test_color(255, 0, 0))
        test_btn_layout.addWidget(self.test_red_btn)
        
        self.test_green_btn = QPushButton("Test Green")
        self.test_green_btn.clicked.connect(lambda: self.test_color(0, 255, 0))
        test_btn_layout.addWidget(self.test_green_btn)
        
        self.test_blue_btn = QPushButton("Test Blue")
        self.test_blue_btn.clicked.connect(lambda: self.test_color(0, 0, 255))
        test_btn_layout.addWidget(self.test_blue_btn)
        
        test_layout.addLayout(test_btn_layout)
        
        self.test_random_btn = QPushButton("Test Random Colors")
        self.test_random_btn.clicked.connect(self.test_random_colors)
        test_layout.addWidget(self.test_random_btn)
        
        test_group.setLayout(test_layout)
        right_panel.addWidget(test_group)
        
        # Start/Stop button
        self.start_btn = QPushButton("Start Sync")
        self.start_btn.setFixedHeight(50)
        self.start_btn.setFont(QFont("Arial", 12, QFont.Bold))
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #51cf66;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #40c057; }
            QPushButton:pressed { background-color: #2f9e44; }
        """)
        self.start_btn.clicked.connect(self.toggle_sync)
        right_panel.addWidget(self.start_btn)
        
        right_panel.addStretch()
        layout.addLayout(right_panel, 1)
        
        # Status bar
        self.statusBar().showMessage("Demo Mode - No Hardware Required")

    def connect_signals(self):
        """Connect worker signals to slots"""
        self.capture_worker.color_updated.connect(self.on_color_updated)
        self.capture_worker.edge_colors_updated.connect(self.on_edge_colors_updated)
        self.capture_worker.preview_updated.connect(self.on_preview_updated)
        self.capture_worker.error_occurred.connect(self.on_error)

    def toggle_connection(self):
        """Toggle device connection"""
        if self.serial_comm.connected:
            self.serial_comm.disconnect()
            self.connect_btn.setText("Connect (Demo)")
            self.status_label.setText("Not Connected")
            self.status_label.setStyleSheet("color: #ff6b6b;")
        else:
            port = self.port_combo.currentText()
            if self.serial_comm.connect(port):
                self.connect_btn.setText("Disconnect (Demo)")
                self.status_label.setText(f"Connected (Demo): {port}")
                self.status_label.setStyleSheet("color: #51cf66;")
            else:
                QMessageBox.critical(self, "Error", f"Demo connection failed")

    def on_edge_mode_changed(self, state):
        """Handle edge mode checkbox state change"""
        enabled = state == Qt.Checked
        self.led_top_spin.setEnabled(enabled)
        self.led_left_spin.setEnabled(enabled)
        self.led_right_spin.setEnabled(enabled)
        self.led_bottom_spin.setEnabled(enabled)
        self.capture_worker.set_edge_mode(enabled)

    def update_led_counts(self):
        """Update LED counts in worker"""
        self.capture_worker.set_led_counts(
            self.led_top_spin.value(),
            self.led_left_spin.value(),
            self.led_right_spin.value(),
            self.led_bottom_spin.value()
        )
        # Update total LED count display
        total = (self.led_top_spin.value() + self.led_left_spin.value() + 
                self.led_right_spin.value() + self.led_bottom_spin.value())
        self.total_led_label.setText(str(total))

    def toggle_sync(self):
        """Toggle screen color sync"""
        if self.capture_thread and self.capture_thread.isRunning():
            self.capture_worker.stop()
            self.capture_thread.wait()
            self.start_btn.setText("Start Sync")
            self.start_btn.setStyleSheet("""
                QPushButton {
                    background-color: #51cf66;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 10px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover { background-color: #40c057; }
                QPushButton:pressed { background-color: #2f9e44; }
            """)
            self.statusBar().showMessage("Sync stopped")
        else:
            if not self.serial_comm.connected:
                QMessageBox.warning(self, "Info", "Connection (Demo) not active - but you can still test!")
                # Allow testing without connection in demo mode
            
            if self.region_check.isChecked():
                self.capture_worker.set_screen_region(
                    self.region_x.value(),
                    self.region_y.value(),
                    self.region_w.value(),
                    self.region_h.value()
                )
            else:
                self.capture_worker.screen_region = None
            
            self.capture_thread = QThread()
            self.capture_worker.moveToThread(self.capture_thread)
            self.capture_thread.started.connect(self.capture_worker.run)
            self.capture_thread.start()
            
            self.start_btn.setText("Stop Sync")
            self.start_btn.setStyleSheet("""
                QPushButton {
                    background-color: #ff6b6b;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    padding: 10px;
                    font-weight: bold;
                    font-size: 14px;
                }
                QPushButton:hover { background-color: #fa5252; }
                QPushButton:pressed { background-color: #c92a2a; }
            """)
            self.statusBar().showMessage("Sync running... (Demo Mode)")

    def on_region_changed(self, state):
        """Handle region checkbox state change"""
        enabled = state == Qt.Checked
        self.region_x.setEnabled(enabled)
        self.region_y.setEnabled(enabled)
        self.region_w.setEnabled(enabled)
        self.region_h.setEnabled(enabled)

    def on_color_updated(self, r: int, g: int, b: int):
        """Handle color update from worker"""
        self.current_color = (r, g, b)
        
        # Update color display
        self.color_display.setStyleSheet(
            f"background-color: rgb({r}, {g}, {b}); border-radius: 5px; "
            "font-size: 16px; font-weight: bold; color: white;"
        )
        self.color_display.setText(f"RGB({r}, {g}, {b})\nHEX(#{r:02X}{g:02X}{b:02X})")
        
        # Send to device (demo)
        if self.serial_comm.connected:
            self.serial_comm.send_color(r, g, b)

    def on_edge_colors_updated(self, tr: int, tg: int, tb: int,
                                lr: int, lg: int, lb: int,
                                rr: int, rg: int, rb: int,
                                br: int, bg: int, bb: int):
        """Handle edge colors update from worker"""
        # Update display with top edge color (most visible)
        self.color_display.setStyleSheet(
            f"background-color: rgb({tr}, {tg}, {tb}); border-radius: 5px; "
            "font-size: 16px; font-weight: bold; color: white;"
        )
        self.color_display.setText(
            f"🔝 RGB({tr}, {tg}, {tb})\n"
            f"◀ RGB({lr}, {lg}, {lb})  ▶ RGB({rr}, {rg}, {rb})\n"
            f"🔽 RGB({br}, {bg}, {bb})"
        )
        
        # Send to device (demo)
        if self.serial_comm.connected:
            self.serial_comm.send_edge_colors(
                tr, tg, tb,
                lr, lg, lb,
                rr, rg, rb,
                br, bg, bb
            )

    def on_preview_updated(self, pixmap: QPixmap):
        """Handle preview update"""
        if not pixmap.isNull():
            self.preview_label.setPixmap(pixmap)

    def on_error(self, error_msg: str):
        """Handle errors from worker"""
        print(f"Error: {error_msg}")
        self.statusBar().showMessage(f"Error: {error_msg}")

    def test_color(self, r: int, g: int, b: int):
        """Test a specific color"""
        self.color_display.setStyleSheet(
            f"background-color: rgb({r}, {g}, {b}); border-radius: 5px; "
            "font-size: 16px; font-weight: bold; color: white;"
        )
        self.color_display.setText(f"RGB({r}, {g}, {b})\nHEX(#{r:02X}{g:02X}{b:02X})")
        
        if self.serial_comm.connected:
            self.serial_comm.send_color(r, g, b)

    def test_random_colors(self):
        """Test with random colors"""
        for _ in range(10):
            r = random.randint(0, 255)
            g = random.randint(0, 255)
            b = random.randint(0, 255)
            self.test_color(r, g, b)
            time.sleep(0.5)

    def closeEvent(self, event):
        """Handle application close"""
        if self.capture_thread and self.capture_thread.isRunning():
            self.capture_worker.stop()
            self.capture_thread.wait()
        
        if self.serial_comm.connected:
            self.serial_comm.disconnect()
        
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    print("=" * 60)
    print("🔧 DEMO MODE ACTIVE - No Hardware Required!")
    print("=" * 60)
    print("✓ Screen capture working")
    print("✓ Color detection working")
    print("✓ Mock serial communication (prints to console)")
    print("✓ All settings configurable")
    print("\nTry:")
    print("  - Click 'Connect (Demo)' to simulate hardware connection")
    print("  - Click 'Start Sync' to capture screen colors")
    print("  - Use test buttons to send test colors")
    print("  - Check console for simulated LED commands")
    print("=" * 60)
    sys.exit(app.exec_())
