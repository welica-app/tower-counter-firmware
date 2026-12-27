/* simulator.c: plays one day on the device and writes down what happens. Leave this file as it is.
   It reads lines "milliseconds,beam". The beam is 1 or 2, and 9 stands for the key. */
#include "device.h"
#include <stdio.h>
#include <stdlib.h>

#define HOUR 3600000u
#define MOST 20000
typedef struct { uint32_t t; int beam; } Input;
static Input input[MOST];
static int inputs, next_input;
static uint32_t now;
static bool key, cleaned, in_handler;

static void stop_if_in_handler(const char *name)
{
    if (in_handler) {
        fprintf(stderr, "%s was called inside on_beam. DEVICE.md does not allow this, and says why.\n", name);
        exit(3);
    }
}

/* Lets the time run. Beams that are cut on the way call the handler at once. */
static void run_to(uint32_t t)
{
    while (next_input < inputs && input[next_input].t <= t) {
        Input i = input[next_input++];
        now = i.t;
        if (i.beam == 9) { key = true; printf("%u key 0\n", now); continue; }
        printf("%u beam %d\n", now, i.beam);
        in_handler = true;
        on_beam((Event){ i.t, (uint8_t)i.beam });
        in_handler = false;
    }
    now = t;
}

uint32_t now_ms(void) { return now; }

void draw_number(int number)
{
    stop_if_in_handler("draw_number");
    printf("%u start %d\n", now, number);
    run_to(now + 2000);
    printf("%u shows %d\n", now, number);
}

void draw_words(const char *words)
{
    stop_if_in_handler("draw_words");
    printf("%u start \"%s\"\n", now, words);
    run_to(now + 2000);
    printf("%u shows \"%s\"\n", now, words);
}

void clean_screen(void)
{
    stop_if_in_handler("clean_screen");
    printf("%u start cleaning\n", now);
    run_to(now + 8000);
    printf("%u end cleaning\n", now);
}

bool cleaning_time(void)
{
    if (cleaned || now < 5 * HOUR) return false;
    cleaned = true;
    return true;
}

bool key_turned(void)
{
    bool answer = key;
    key = false;
    return answer;
}

/* Two different beams within 0.3 seconds are one person. */
int direction(Event e)
{
    static Event first;
    static bool half = false;
    stop_if_in_handler("direction");
    if (half && first.beam != e.beam && e.time_ms - first.time_ms <= 300) {
        half = false;
        return e.beam == 2 ? 1 : -1;
    }
    first = e;
    half = true;
    return 0;
}

int main(int count, char **words)
{
    if (count < 2) return 2;
    FILE *f = fopen(words[1], "r");
    if (!f) return 2;
    while (inputs < MOST && fscanf(f, "%u,%d", &input[inputs].t, &input[inputs].beam) == 2) inputs++;
    fclose(f);
    while (now < 7 * HOUR) {
        loop();
        run_to(now + 10);
    }
    return 0;
}
