#include <Adafruit_NeoPixel.h>

// Pin definitions
#define LED_PIN 5           // GPIO5 (or your preferred GPIO pin)
#define NUM_LEDS 60         // Total addressable LEDs on strip
#define BAUD_RATE 115200

// LED strip object
Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);

// Color storage for different modes
uint8_t currentR = 0, currentG = 0, currentB = 0;  // Single color mode

// Edge LED counts
uint16_t ledTop = 15;
uint16_t ledLeft = 15;
uint16_t ledRight = 15;
uint16_t ledBottom = 15;

// Edge colors (4-edge mode)
uint8_t topR = 0, topG = 0, topB = 0;
uint8_t leftR = 0, leftG = 0, leftB = 0;
uint8_t rightR = 0, rightG = 0, rightB = 0;
uint8_t bottomR = 0, bottomG = 0, bottomB = 0;

// Mode indicator
bool edgeMode = false;

void setup() {
  // Initialize serial communication
  Serial.begin(BAUD_RATE);
  delay(500);
  
  // Initialize LED strip
  strip.begin();
  strip.show();
  
  // Turn off all LEDs initially
  strip.fill(strip.Color(0, 0, 0));
  strip.show();
  
  Serial.println("RGB LED System Ready - Multi-Edge Support");
  Serial.println("Single Color: FF,RR,GG,BB");
  Serial.println("4-Edge Mode: FE,TR,TG,TB,LR,LG,LB,RR,RG,RB,BR,BG,BB");
  Serial.print("Total LEDs: ");
  Serial.println(NUM_LEDS);
  Serial.print("Edge Config: Left=");
  Serial.print(ledLeft);
  Serial.print(" Top=");
  Serial.print(ledTop);
  Serial.print(" Right=");
  Serial.print(ledRight);
  Serial.print(" Bottom=");
  Serial.println(ledBottom);
}

void loop() {
  // Check for incoming serial data
  if (Serial.available() > 0) {
    String data = Serial.readStringUntil('\n');
    data.trim();
    
    // Check protocol type and parse accordingly
    if (data.startsWith("FE")) {
      // 4-Edge mode
      if (parseEdgeColors(data)) {
        edgeMode = true;
        updateEdgeLEDs();
      }
    } else if (data.startsWith("FF")) {
      // Single color mode
      if (parseColor(data)) {
        edgeMode = false;
        updateLEDs();
      }
    }
  }
}


// ===== SINGLE COLOR MODE =====
bool parseColor(String data) {
  // Expected format: FF,RR,GG,BB
  // Example: FF,FF,00,00 (Red)
  
  data.trim();
  
  if (!data.startsWith("FF")) {
    return false;
  }
  
  // Split by comma
  int firstComma = data.indexOf(',');
  int secondComma = data.indexOf(',', firstComma + 1);
  int thirdComma = data.indexOf(',', secondComma + 1);
  
  if (firstComma == -1 || secondComma == -1 || thirdComma == -1) {
    return false;
  }
  
  // Extract color values
  String rStr = data.substring(firstComma + 1, secondComma);
  String gStr = data.substring(secondComma + 1, thirdComma);
  String bStr = data.substring(thirdComma + 1);
  
  // Convert from hex string to decimal
  currentR = (uint8_t)strtol(rStr.c_str(), NULL, 16);
  currentG = (uint8_t)strtol(gStr.c_str(), NULL, 16);
  currentB = (uint8_t)strtol(bStr.c_str(), NULL, 16);
  
  // Debug output
  Serial.print("[Single] R=");
  Serial.print(currentR);
  Serial.print(" G=");
  Serial.print(currentG);
  Serial.print(" B=");
  Serial.println(currentB);
  
  return true;
}

void updateLEDs() {
  // Set all LEDs to the received single color
  uint32_t color = strip.Color(currentR, currentG, currentB);
  
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, color);
  }
  
  strip.show();
}

// ===== 4-EDGE MODE =====
bool parseEdgeColors(String data) {
  // Expected format: FE,TR,TG,TB,LR,LG,LB,RR,RG,RB,BR,BG,BB
  // Example: FE,FF,00,00,00,FF,00,00,00,FF,FF,FF,00
  //          (Top=Red, Left=Green, Right=Blue, Bottom=Yellow)
  
  data.trim();
  
  if (!data.startsWith("FE")) {
    return false;
  }
  
  // Remove "FE," prefix
  data = data.substring(3);
  
  // Parse 12 hex color values separated by commas
  String colors[12];
  int index = 0;
  int lastComma = -1;
  
  // Split the string into 12 parts
  for (int i = 0; i < data.length() && index < 12; i++) {
    if (data[i] == ',' || i == data.length() - 1) {
      int start = lastComma + 1;
      int end = (i == data.length() - 1) ? i + 1 : i;
      
      if (data[i] != ',') end = i + 1;
      
      if (end > start) {
        colors[index] = data.substring(start, end);
        index++;
      }
      lastComma = i;
    }
  }
  
  // Need exactly 12 color values
  if (index != 12) {
    Serial.println("Error: Expected 12 hex values for 4-edge mode");
    return false;
  }
  
  // Convert hex strings to RGB values for each edge
  topR = (uint8_t)strtol(colors[0].c_str(), NULL, 16);
  topG = (uint8_t)strtol(colors[1].c_str(), NULL, 16);
  topB = (uint8_t)strtol(colors[2].c_str(), NULL, 16);
  
  leftR = (uint8_t)strtol(colors[3].c_str(), NULL, 16);
  leftG = (uint8_t)strtol(colors[4].c_str(), NULL, 16);
  leftB = (uint8_t)strtol(colors[5].c_str(), NULL, 16);
  
  rightR = (uint8_t)strtol(colors[6].c_str(), NULL, 16);
  rightG = (uint8_t)strtol(colors[7].c_str(), NULL, 16);
  rightB = (uint8_t)strtol(colors[8].c_str(), NULL, 16);
  
  bottomR = (uint8_t)strtol(colors[9].c_str(), NULL, 16);
  bottomG = (uint8_t)strtol(colors[10].c_str(), NULL, 16);
  bottomB = (uint8_t)strtol(colors[11].c_str(), NULL, 16);
  
  // Debug output
  Serial.print("[4-Edge] Top=RGB(");
  Serial.print(topR); Serial.print(",");
  Serial.print(topG); Serial.print(",");
  Serial.print(topB); Serial.print(") ");
  Serial.print("Left=RGB(");
  Serial.print(leftR); Serial.print(",");
  Serial.print(leftG); Serial.print(",");
  Serial.print(leftB); Serial.print(") ");
  Serial.print("Right=RGB(");
  Serial.print(rightR); Serial.print(",");
  Serial.print(rightG); Serial.print(",");
  Serial.print(rightB); Serial.print(") ");
  Serial.print("Bottom=RGB(");
  Serial.print(bottomR); Serial.print(",");
  Serial.print(bottomG); Serial.print(",");
  Serial.print(bottomB); Serial.println(")");
  
  return true;
}

void updateEdgeLEDs() {
  // Physical strip order: Left -> Top -> Right -> Bottom
  int currentLED = 0;
  
  // LEFT edge starts at LED 0
  uint32_t leftColor = strip.Color(leftR, leftG, leftB);
  for (int i = 0; i < ledLeft && currentLED < NUM_LEDS; i++) {
    strip.setPixelColor(currentLED, leftColor);
    currentLED++;
  }
  
  // TOP edge
  uint32_t topColor = strip.Color(topR, topG, topB);
  for (int i = 0; i < ledTop && currentLED < NUM_LEDS; i++) {
    strip.setPixelColor(currentLED, topColor);
    currentLED++;
  }
  
  // RIGHT edge
  uint32_t rightColor = strip.Color(rightR, rightG, rightB);
  for (int i = 0; i < ledRight && currentLED < NUM_LEDS; i++) {
    strip.setPixelColor(currentLED, rightColor);
    currentLED++;
  }
  
  // BOTTOM edge
  uint32_t bottomColor = strip.Color(bottomR, bottomG, bottomB);
  for (int i = 0; i < ledBottom && currentLED < NUM_LEDS; i++) {
    strip.setPixelColor(currentLED, bottomColor);
    currentLED++;
  }
  
  // Turn off any remaining LEDs if total is less than NUM_LEDS
  for (int i = currentLED; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, strip.Color(0, 0, 0));
  }
  
  strip.show();
}

/*
 * NOTES:
 * - Connect LED strip power (5V) and ground properly
 * - Use appropriate power supply (5V, high amperage)
 * - GPIO5 can be changed to GPIO4, 12, 13, 14, 15, 21, 22, 25, 26, 27
 * - Ensure proper level shifting if needed (3.3V ESP32 to 5V LEDs)
 * 
 * EDGE LED CONFIGURATION:
 * - Modify ledTop, ledLeft, ledRight, ledBottom values to match your physical layout
 * - Total should match NUM_LEDS for optimal performance
 * - Physical strip order: Left=15, Top=15, Right=15, Bottom=15 (LED 0-14, 15-29, 30-44, 45-59)
 * 
 * MODES:
 * 1. Single Color (FF,RR,GG,BB): All LEDs same color
 * 2. 4-Edge Mode (FE,...): Different color for each edge
 */
