#pragma once
#include "state.h"

void displayBegin();
void displayBoot(const char* line1, const char* line2 = "");
void displayState(const TrackState& state);
