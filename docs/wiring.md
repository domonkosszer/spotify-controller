# Wiring: ESP32 + 1.3" SH1106 OLED Rotary Encoder Module

Assumption: combined module with OLED and EC11 on one PCB, but electrically separate pins. This is common for the AliExpress/SAMIROB-style module.

## OLED I2C

```text
OLED VCC -> ESP32 3V3
OLED GND -> ESP32 GND
OLED SCL -> ESP32 GPIO 22
OLED SDA -> ESP32 GPIO 21
```

Use 3.3V if possible. The module may tolerate 5V, but ESP32 logic is 3.3V.

## EC11 rotary encoder

```text
Encoder CLK/A -> ESP32 GPIO 32
Encoder DT/B  -> ESP32 GPIO 33
Encoder SW    -> ESP32 GPIO 25
Encoder GND   -> ESP32 GND
Encoder +     -> optional 3V3 if the module requires it
```

The firmware uses `INPUT_PULLUP`, so button/encoder pins should pull to GND when active.

## Optional buttons

```text
BACK / PREV    -> ESP32 GPIO 26
CONFIRM / NEXT -> ESP32 GPIO 27
Button GND     -> ESP32 GND
```

If you do not wire optional buttons, set these in `config.h`:

```cpp
#define BUTTON_PREVIOUS_PIN -1
#define BUTTON_NEXT_PIN -1
```

## Firmware pin config

Edit:

```text
firmware/esp32_spotify_controller/src/config.h
```

Start from:

```bash
cp firmware/esp32_spotify_controller/src/config.example.h firmware/esp32_spotify_controller/src/config.h
```
