#pragma once
#include <math.h>
#include "centroids.h"

// Protocol: forward, reverse, right, left, stop (1..5).
inline int classifyGesture(float x, float y, float z) {
  const float input[] = {x, y, z};
  float normalized[3];
  for (int j = 0; j < 3; ++j) {
    if (!isfinite(input[j])) return 5;
    normalized[j] = (input[j] - center[j]) / scaleXYZ[j];
  }
  float best = INFINITY;
  int command = 5;
  for (int i = 0; i < 5; ++i) {
    float distance = 0;
    for (int j = 0; j < 3; ++j) {
      const float delta = normalized[j] - centroids[i][j];
      distance += delta * delta;
    }
    if (distance < best) {
      best = distance;
      command = i + 1;
    }
  }
  return command;
}
