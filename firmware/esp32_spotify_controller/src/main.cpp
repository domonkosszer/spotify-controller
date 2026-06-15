#include <Arduino.h>
#include <WiFi.h>
#include "config.h"
#include "api_client.h"
#include "display.h"
#include "input.h"

SpotifyApiClient api(API_BASE_URL, API_KEY);
TrackState state;
unsigned long lastStatusMs = 0;
const unsigned long STATUS_INTERVAL_MS = 1500;

void connectWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  displayBoot("Connecting WiFi", WIFI_SSID);
  while (WiFi.status() != WL_CONNECTED) {
    delay(300);
  }
  displayBoot("WiFi connected", WiFi.localIP().toString().c_str());
  delay(700);
}

void setup() {
  Serial.begin(115200);
  displayBegin();
  inputBegin();
  displayBoot("Booting...");
  connectWifi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    displayBoot("WiFi lost", "Reconnecting...");
    connectWifi();
  }

  InputEvent event = readInput();
  bool commandSent = false;
  switch (event) {
    case INPUT_PLAY_PAUSE: commandSent = api.playPause(); break;
    case INPUT_NEXT: commandSent = api.next(); break;
    case INPUT_PREVIOUS: commandSent = api.previous(); break;
    case INPUT_VOLUME_UP: commandSent = api.volumeDelta(5); break;
    case INPUT_VOLUME_DOWN: commandSent = api.volumeDelta(-5); break;
    default: break;
  }
  if (commandSent) lastStatusMs = 0; // refresh immediately after command

  if (millis() - lastStatusMs > STATUS_INTERVAL_MS) {
    lastStatusMs = millis();
    api.fetchStatus(state);
    displayState(state);
  }
  delay(10);
}
