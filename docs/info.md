<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

This project is an 8-bit up-counter. While the enable input EN (`ui[0]`) is high, the counter
increases by one on every rising edge of the clock. While EN is low, it holds its value.
After 255 it wraps back to 0. Pulling `rst_n` low resets the counter to 0.
The current count is shown on the eight dedicated outputs `uo[7:0]` (COUNT[7:0]).
The bidirectional pins are not used and are set as inputs.

## How to test

1. Hold `rst_n` low for a few clock cycles, then release it. The outputs should read 0.
2. Set EN (`ui[0]`) high. The value on `uo[7:0]` should increase by one every clock cycle.
3. Set EN low. The value should stop changing.
4. With EN high for 256 cycles, the count should return to the same value (it wraps around).

On the demo board, use a slow clock (a few Hz) so you can watch the count on the output LEDs
or the 7-segment display.

## External hardware

None.
