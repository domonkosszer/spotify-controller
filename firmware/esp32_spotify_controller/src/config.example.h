#pragma once

#define WIFI_SSID "your_wifi_ssid"
#define WIFI_PASSWORD "your_wifi_password"

// Example: http://192.168.178.53:8088 or http://100.108.237.48:8088 over Tailscale-capable network.
#define API_BASE_URL "http://192.168.178.53:8088"
#define API_KEY "change_me_to_the_same_value_as_SPOTIFY_BRIDGE_API_KEY"

// OLED I2C defaults for ESP32 DevKit.
#define OLED_SDA_PIN 21
#define OLED_SCL_PIN 22

// EC11 encoder pins. Adjust to your module labels.
#define ENCODER_CLK_PIN 32
#define ENCODER_DT_PIN 33
#define ENCODER_SW_PIN 25

// Optional buttons on the combined module. Set to -1 if not wired.
#define BUTTON_PREVIOUS_PIN 26
#define BUTTON_NEXT_PIN 27
