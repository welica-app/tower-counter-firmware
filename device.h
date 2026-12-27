/* device.h: what the device offers to firmware.c. Leave this file as it is. */
#ifndef DEVICE_H
#define DEVICE_H
#include <stdbool.h>
#include <stdint.h>

/* One beam was cut. An event takes 8 bytes of memory. */
typedef struct {
    uint32_t time_ms;   /* when, in thousandths of a second since 10:00 */
    uint8_t beam;       /* which beam, 1 or 2 */
} Event;

/* You write these two in firmware.c. */
void on_beam(Event e);
void loop(void);

/* The device has these ready for you. DEVICE.md says how long each one takes. */
void draw_number(int number);        /* shows a number on the sign */
void draw_words(const char *words);  /* shows words, such as draw_words("CLOSED") */
void clean_screen(void);
bool cleaning_time(void);            /* true once a day, at 15:00 */
bool key_turned(void);               /* true once after the guard has turned the key */
int direction(Event e);              /* 1: a person went up. -1: a person came down. 0: not finished yet */
uint32_t now_ms(void);               /* the time now, in thousandths of a second since 10:00 */

#endif
