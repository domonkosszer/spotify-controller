#include "display.h"
#include "config.h"
#include <Wire.h>
#include <U8g2lib.h>

U8G2_SH1106_128X64_NONAME_F_HW_I2C u8g2(U8G2_R0, U8X8_PIN_NONE);

static String fit(String s, int maxChars) {
  if (s.length() <= maxChars) return s;
  return s.substring(0, maxChars - 1) + "~";
}

void displayBegin() {
  Wire.begin(OLED_SDA_PIN, OLED_SCL_PIN);
  u8g2.begin();
  u8g2.setFont(u8g2_font_6x12_tf);
}

void displayBoot(const char* line1, const char* line2) {
  u8g2.clearBuffer();
  u8g2.drawStr(0, 14, "Spotify Ctrl");
  u8g2.drawStr(0, 34, line1);
  if (line2 && strlen(line2) > 0) u8g2.drawStr(0, 50, line2);
  u8g2.sendBuffer();
}

void displayState(const TrackState& state) {
  u8g2.clearBuffer();
  if (!state.serverOnline) {
    u8g2.drawStr(0, 14, "Server offline");
    u8g2.drawStr(0, 34, "Retrying...");
    u8g2.sendBuffer();
    return;
  }
  if (!state.ok) {
    u8g2.drawStr(0, 14, "Spotify error");
    u8g2.drawStr(0, 34, fit(state.message, 21).c_str());
    u8g2.sendBuffer();
    return;
  }

  String icon = state.isPlaying ? ">" : "||";
  u8g2.drawStr(0, 11, (icon + " " + fit(state.title, 18)).c_str());
  u8g2.drawStr(0, 27, fit(state.artist, 21).c_str());
  String vol = state.volume >= 0 ? "Vol " + String(state.volume) + "%" : "Vol --";
  u8g2.drawStr(0, 45, vol.c_str());
  if (state.device.length() > 0) u8g2.drawStr(0, 62, fit(state.device, 21).c_str());
  u8g2.sendBuffer();
}
