#include <stdio.h>
#include "../firmware/transmitter/classifier.h"

int main() {
  if (classifyGesture(NAN, 1, 2) != 5 || classifyGesture(1, INFINITY, 2) != 5)
    return 1;
  float x, y, z;
  while (scanf("%f%f%f", &x, &y, &z) == 3)
    printf("%d\n", classifyGesture(x, y, z));
  return 0;
}
