#include "api_client.h"
#include <HTTPClient.h>
#include <ArduinoJson.h>

SpotifyApiClient::SpotifyApiClient(const char* baseUrl, const char* apiKey)
  : _baseUrl(baseUrl), _apiKey(apiKey) {}

static void addHeaders(HTTPClient& http, const String& apiKey) {
  http.addHeader("Content-Type", "application/json");
  if (apiKey.length() > 0) http.addHeader("X-API-Key", apiKey);
}

bool SpotifyApiClient::fetchStatus(TrackState& state) {
  HTTPClient http;
  http.setTimeout(2500);
  http.begin(_baseUrl + "/status");
  addHeaders(http, _apiKey);
  int code = http.GET();
  if (code <= 0) {
    state.serverOnline = false;
    state.message = "Server offline";
    http.end();
    return false;
  }
  state.serverOnline = true;
  String body = http.getString();
  http.end();

  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, body);
  if (err) {
    state.ok = false;
    state.message = "Bad JSON";
    return false;
  }
  if (code >= 400 || doc["ok"] == false) {
    state.ok = false;
    if (doc["detail"]["message"].is<const char*>()) state.message = doc["detail"]["message"].as<String>();
    else if (doc["error"]["message"].is<const char*>()) state.message = doc["error"]["message"].as<String>();
    else state.message = "API error " + String(code);
    return false;
  }

  state.ok = true;
  state.isPlaying = doc["spotify"]["is_playing"] | false;
  state.deviceAvailable = doc["spotify"]["device_available"] | false;
  state.device = doc["spotify"]["active_device_name"] | "";
  state.volume = doc["volume"] | -1;

  if (doc["track"].isNull()) {
    state.title = "Spotify idle";
    state.artist = doc["message"] | "Press knob";
  } else {
    state.title = doc["track"]["title"] | "Unknown track";
    state.artist = doc["track"]["artist"] | "Unknown artist";
  }
  state.message = "OK";
  return true;
}

bool SpotifyApiClient::post(const String& path) {
  HTTPClient http;
  http.setTimeout(2500);
  http.begin(_baseUrl + path);
  addHeaders(http, _apiKey);
  int code = http.POST("");
  http.end();
  return code >= 200 && code < 300;
}

bool SpotifyApiClient::playPause() { return post("/playpause"); }
bool SpotifyApiClient::next() { return post("/next"); }
bool SpotifyApiClient::previous() { return post("/previous"); }
bool SpotifyApiClient::volumeDelta(int delta) { return post("/volume?delta=" + String(delta)); }
