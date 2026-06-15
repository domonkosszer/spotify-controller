#pragma once

enum InputEvent {
  INPUT_NONE,
  INPUT_PLAY_PAUSE,
  INPUT_NEXT,
  INPUT_PREVIOUS,
  INPUT_VOLUME_UP,
  INPUT_VOLUME_DOWN
};

void inputBegin();
InputEvent readInput();
