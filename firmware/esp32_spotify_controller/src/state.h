#pragma once
#include <Arduino.h>

struct TrackState {
  bool ok = false;
  bool isPlaying = false;
  bool serverOnline = false;
  bool deviceAvailable = false;
  String title = "";
  String artist = "";
  String device = "";
  int volume = -1;
  String message = "Booting...";
};
