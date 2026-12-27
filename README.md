# Twelve people in an empty tower

## Set-up, about 25 minutes

1. Unpack the ZIP into its own folder. Open the folder in a text editor with a terminal, such as Visual Studio Code.
2. Type `python3 --version`. You need 3.9 or newer, from python.org. On Windows, type `py` in place of `python3`.
3. Type `git --version`. It is free, from git-scm.com.
4. Type `python3 run.py start`. You are done when it says "Ready". A compiler turns C into a program that runs. If you have no compiler, this fetches Zig, a free one (100 MB to download, 430 MB on the disk).

**Nothing can be installed?** Use Google Colab in the browser, with a Google account. Upload the ZIP. Type `!unzip` and its name, then `%cd` and the folder. Put `!` before each command. Colab does not keep your files, so before you close it, type `!zip -r /content/save.zip .` and download this file.

## The commands

Each one starts with `python3 run.py`.

| Command | What it does |
|---|---|
| `score` | scores all days, and `score busy` only one. `scores.txt` keeps the results |
| `score mine` | plays your own day, `my_day.csv` |
| `look busy` | shows sign and hand count every half hour |
| `look busy 14:00` | shows every minute, for half an hour |
| `record busy 14:06` | shows the chip's record of one minute |
| `open 3` | unpacks part 3, 4 or 5 |
| `logbook 1` | shows one part of your logbook, for the app |

To save a version: `git add -A`, then `git commit -m "Why I changed it"`.
