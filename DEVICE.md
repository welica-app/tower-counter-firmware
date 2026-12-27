# The device

The tower is open from 10:00 to 17:00. The drawing shows where everything is.

## What it has

- **Two beams of light.** Everybody who goes up or comes down cuts both, one after the other. The program sees from the order if a person goes up or down. The team has checked this part, and it is right.
- **A display.** It is easy to read in sunlight, but it is slow.
- **A key switch.** The guard turns the key when he has walked through the tower and seen that it is empty. He always does this after closing time. He can also do it during the day.

## How long things take

| What | Time |
|---|---|
| A person walks through both beams | 0.1 to 0.25 seconds |
| The display draws a number or words | 2 seconds |
| The display cleans itself, once a day at 15:00 | 8 seconds |

The main program waits until the display has finished. The handler `on_beam` does not wait. The chip calls it at once, also in the middle of a drawing.

## The rules

1. The handler only saves what came in. It does not count, and it does not draw. While the handler runs, the chip notices no other beam, so it has to be very short.
2. The display cannot draw faster, and the cleaning cannot be left out. Without it, the display of this device gets harder to read every day.
3. You change `firmware.c`. The files `device.h` and `simulator.c` stay as they are.

## How the score counts

- The sign and the hand count are compared at 16:59.
- "Minutes wrong" adds up the times when the sign shows another number than the hand count. A time of less than one minute does not count, because the display needs a moment.
