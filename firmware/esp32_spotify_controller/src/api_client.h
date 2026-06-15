#pragma once
#include <Arduino.h>
#include "state.h"

class SpotifyApiClient {
public:
  SpotifyApiClient(const char* baseUrl, const char* apiKey);
  bool fetchStatus(TrackState& state);
  bool playPause();
  bool next();
  bool previous();
  bool volumeDelta(int delta);
private:
  String _baseUrl;
  String _apiKey;
  bool post(const String& path);
};
