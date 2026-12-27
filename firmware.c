/* firmware.c: the program on the chip. This is the file that you change. */
#include "device.h"

static int inside = 0;                  /* how many people are in the tower */
static volatile bool waiting = false;   /* is there something to do? */
static Event saved;                     /* what came from the beams */

/* The chip calls this by itself, each time a beam is cut. */
void on_beam(Event e)
{
    saved = e;
    waiting = true;
}

/* The chip calls this again and again, all day long. */
void loop(void)
{
    if (cleaning_time()) {
        clean_screen();
    }

    if (key_turned()) {
        inside = 0;
        draw_number(inside);
    }

    if (waiting) {
        Event e = saved;
        waiting = false;
        int step = direction(e);
        if (step != 0) {
            inside = inside + step;
            draw_number(inside);
        }
    }
}
