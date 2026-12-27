"""Builds firmware.c, plays days on it and scores the sign. README.md lists the commands."""
import csv
import hashlib
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import compiler

HERE = Path(__file__).resolve().parent
BUILD = HERE / ".build"
DAYS = ["quiet", "busy", "class", "new"]
CLOSE = 419 * 60000          # 16:59, in milliseconds since 10:00
FREE_BYTES = 48


def stop(text):
    sys.exit(text)


def ms(text):
    try:
        h, m, s = (text.strip() + ":0:0").split(":")[:3]
        return round(((int(h) - 10) * 3600 + int(m) * 60 + float(s)) * 1000)
    except ValueError:
        stop(f"I cannot read the time {text}. Write it like 10:05:03.0")


def clock(t, parts=3):
    s = 36000 + t / 1000
    text = f"{int(s // 3600)}:{int(s // 60 % 60):02}"
    return text if parts == 2 else text + f":{t / 1000 % 60:06.3f}"


# ---------------------------------------------------------------- build and play
def build():
    queue = HERE / "part_3" / "queue.c"
    files = [HERE / "firmware.c", HERE / "simulator.c"] + ([queue] if queue.exists() else [])
    extra = []
    if queue.exists():
        found = re.search(r"#define\s+PLACES\s+(\d+)", (HERE / "part_3" / "queue.h").read_text(encoding="utf-8"))
        size = int(found[1]) * 8 if found else 0
        if not 0 < size <= FREE_BYTES:
            stop(f"Not built. This queue needs {size} bytes, and the chip has {FREE_BYTES} bytes free for it.")
        extra = ["-I", str(HERE / "part_3")]
    text = b"".join(f.read_bytes() for f in files + sorted(HERE.glob("*.h")) + sorted(HERE.glob("part_3/*.h")))
    program = BUILD / ("tower_" + hashlib.sha256(text).hexdigest()[:12] + (".exe" if os.name == "nt" else ""))
    if program.exists():
        return program
    command = compiler.find() or stop("There is no C compiler yet. Run the command start first.")
    BUILD.mkdir(exist_ok=True)
    r = subprocess.run(command + ["-std=c99", "-O1", "-Wall", "-I", str(HERE), *extra, *map(str, files), "-o", str(program)],
                       capture_output=True, text=True)
    if r.returncode:
        stop(r.stderr + "\nNot built. The first line with the word error says where to look.")
    if "warning:" in r.stderr:
        print(r.stderr)
    return program


def load(day):
    """The beams and the hand count of one day."""
    if day == "mine":
        beams, hand = [], []
        with open(HERE / "my_day.csv", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if not (row.get("time") or "").strip():
                    continue
                way = (row.get("direction") or "").strip().lower()
                if way not in ("up", "down"):
                    stop("my_day.csv: the direction must be up or down.")
                t = ms(row["time"])
                beams += [(t, 1 if way == "up" else 2), (t + 200, 2 if way == "up" else 1)]
                hand.append((t + 200, 1 if way == "up" else -1))
        return sorted(beams), sorted(hand)
    if not (HERE / "days" / f"{day}_beams.csv").exists():
        stop(f"There is no day with the name {day}. You have: {', '.join(known() + ['mine'])}")
    with open(HERE / "days" / f"{day}_beams.csv", encoding="utf-8", newline="") as f:
        beams = [(ms(r["time"]), 9 if r["beam"] == "key" else int(r["beam"])) for r in csv.DictReader(f)]
    with open(HERE / "days" / f"{day}_hand_count.csv", encoding="utf-8", newline="") as f:
        hand = [(ms(r["time"]), 1 if r["direction"] == "up" else -1) for r in csv.DictReader(f)]
    return beams, hand


def known():
    return [d for d in DAYS if (HERE / "days" / f"{d}_beams.csv").exists()]


def play(day):
    """Plays the day. Gives back everything that happened, and the hand count."""
    program = build()
    beams, hand = load(day)
    BUILD.mkdir(exist_ok=True)
    tape = BUILD / f"{day}.txt"
    tape.write_text("".join(f"{t},{b}\n" for t, b in beams))
    try:
        r = subprocess.run([str(program), str(tape)], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        stop("The program never came to the end of the day. Does a while in firmware.c never finish?")
    if r.returncode:
        stop(r.stderr or "The program broke off before the end of the day.")
    log = []
    for line in r.stdout.splitlines():
        t, what, value = line.split(" ", 2)
        log.append((int(t), what, value.strip('"')if value[:1] == '"' else value, value[:1] == '"'))
    return log, hand


def state_at(log, hand, t):
    sign = "0"
    for when, what, value, _ in log:
        if when <= t and what == "shows":
            sign = value
    return sign, sum(step for when, step in hand if when <= t)


# ---------------------------------------------------------------- score
def measure(day):
    log, hand = play(day)
    changes = [(t, 0, value, words) for t, what, value, words in log if what == "shows" and t <= CLOSE]
    changes = sorted(changes + [(t, 1, step, False) for t, step in hand if t <= CLOSE], key=lambda c: c[0]) + [(CLOSE, 2, 0, False)]
    sign, words, real, since, before = "0", False, 0, 0, "right"
    total = {"right": 0, "wrong": 0, "unsure": 0}
    for t, kind, value, is_words in changes:
        if kind == 0:
            sign, words = value, is_words
        elif kind == 1:
            real += value
        now = "unsure" if words else "right" if int(sign) == real else "wrong"
        if now != before or kind == 2:
            if t - since >= 60000:
                total[before] += t - since
            before, since = now, t
    return sign, real, round(total["wrong"] / 60000), round(total["unsure"] / 60000)


def score(days):
    later = (HERE / "part_4").exists()
    lines = [f"{'day':8}{'sign at 16:59':>18}{'hand count':>12}{'minutes wrong':>15}" + (f"{'minutes unsure':>16}" if later else "")]
    for day in days:
        sign, real, wrong, unsure = measure(day)
        lines.append(f"{day:8}{sign:>18}{real:>12}{wrong:>15}" + (f"{unsure:>16}" if later else ""))
    text = "\n".join(lines)
    print(text)
    with open(HERE / "scores.txt", "a", encoding="utf-8") as f:
        f.write(text + "\n\n")


def look(day, start=None):
    log, hand = play(day)
    first, step, count = (0, 30, 15) if start is None else (ms(start) // 60000, 1, 31)
    print(f"{'time':8}{'sign':>18}{'hand count':>12}")
    for i in range(count):
        t = min((first + i * step) * 60000, CLOSE)
        sign, real = state_at(log, hand, t)
        print(f"{clock(t, 2):8}{sign:>18}{real:>12}")
        if t == CLOSE:
            break


def record(day, start):
    log, _ = play(day)
    begin = ms(start) // 60000 * 60000
    print(f"What the chip wrote down in the minute from {clock(begin, 2)}")
    names = {"beam": "beam {} is cut", "start": "the display starts to draw {}", "shows": "the sign shows {}", "end": "the display has finished {}", "key": "the guard turns the key"}
    some = False
    for t, what, value, _ in log:
        if begin <= t < begin + 60000:
            some = True
            text = "the display starts to clean itself" if (what, value) == ("start", "cleaning") else "the display is clean" if what == "end" else names[what].format(value)
            print(f"{clock(t)}  {text}")
    if not some:
        print("Nothing happened in this minute.")


# ---------------------------------------------------------------- the rest
def git(*words, check=True):
    return subprocess.run(["git", *words], cwd=HERE, capture_output=True, text=True, check=check)


def start():
    if compiler.find() is None:
        print("Fetching a free C compiler into the folder .venv. This takes a few minutes.")
        compiler.install()
    if not (HERE / ".git").exists():
        git("init")
        if not git("config", "user.email", check=False).stdout.strip():
            git("config", "user.name", "Learner")
            git("config", "user.email", "learner@example.com")
        git("add", "-A")
        git("commit", "-m", "The firmware as I received it")
    build()
    print("Ready. The firmware is built, and Git has saved the first version.")


def open_part(n):
    f = HERE / "later" / f"part_{n}.zip"
    if not f.exists():
        stop("You can open part 3, 4 or 5.")
    if (HERE / f"part_{n}").exists():
        stop(f"Part {n} is open already.")
    with zipfile.ZipFile(f) as z:
        z.extractall(HERE)
        print(f"Part {n} is open. New files: " + ", ".join(x for x in z.namelist() if not x.endswith("/")))


def logbook(n):
    text = (HERE / "logbook.md").read_text(encoding="utf-8")
    found = re.search(rf"^## Part {n}\b.*?(?=^## Part |\Z)", text, re.M | re.S)
    if not found:
        stop("Write a number from 1 to 5.")
    print(found[0].strip() + f"\n\n({len(found[0].strip())} characters. The box takes 3,000.)")


def main(words):
    action, rest = (words[0] if words else ""), words[1:]
    if action == "start" and not rest:
        start()
    elif action == "score" and len(rest) < 2:
        score(rest or known())
    elif action == "look" and len(rest) in (1, 2):
        look(*rest)
    elif action == "record" and len(rest) == 2:
        record(*rest)
    elif action == "open" and len(rest) == 1:
        open_part(rest[0])
    elif action == "logbook" and len(rest) == 1:
        logbook(rest[0])
    else:
        stop("I do not know this command. README.md lists all of them.")


if __name__ == "__main__":
    main(sys.argv[1:])
