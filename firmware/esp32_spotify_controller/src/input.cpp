#include "input.h"
#include "config.h"
#include <Arduino.h>

static int lastClk = HIGH;
static unsigned long lastButtonMs = 0;
static unsigned long lastRotateMs = 0;

static bool pressed(int pin) {
  if (pin < 0) return false;
  if (digitalRead(pin) == LOW && millis() - lastButtonMs > 250) {
    lastButtonMs = millis();
    return true;
  }
  return false;
}

void inputBegin() {
  pinMode(ENCODER_CLK_PIN, INPUT_PULLUP);
  pinMode(ENCODER_DT_PIN, INPUT_PULLUP);
  pinMode(ENCODER_SW_PIN, INPUT_PULLUP);
#if BUTTON_PREVIOUS_PIN >= 0
  pinMode(BUTTON_PREVIOUS_PIN, INPUT_PULLUP);
#endif
#if BUTTON_NEXT_PIN >= 0
  pinMode(BUTTON_NEXT_PIN, INPUT_PULLUP);
#endif
  lastClk = digitalRead(ENCODER_CLK_PIN);
}

InputEvent readInput() {
  if (pressed(ENCODER_SW_PIN)) return INPUT_PLAY_PAUSE;
#if BUTTON_PREVIOUS_PIN >= 0
  if (pressed(BUTTON_PREVIOUS_PIN)) return INPUT_PREVIOUS;
#endif
#if BUTTON_NEXT_PIN >= 0
  if (pressed(BUTTON_NEXT_PIN)) return INPUT_NEXT;
#endif

  int clk = digitalRead(ENCODER_CLK_PIN);
  if (clk != lastClk && clk == LOW && millis() - lastRotateMs > 120) {
    lastRotateMs = millis();
    int dt = digitalRead(ENCODER_DT_PIN);
    lastClk = clk;
    return (dt != clk) ? INPUT_VOLUME_UP : INPUT_VOLUME_DOWN;
  }
  lastClk = clk;
  return INPUT_NONE;
}
