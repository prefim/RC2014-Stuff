# RC2014 Stuff

Three programs and two tools for the [RC2014](https://rc2014.co.uk/) Z80 computer running CP/M 2.2. Everything you see is text and colour codes sent down a serial cable to PuTTY. There is no video hardware involved.

| | File to paste | Type this |
|---|---|---|
| **VOID80**, a solid 3D space trading and combat game | `void80.txt` | `VOID80` |
| **MEGA80**, a full-screen megademo | `mega80.txt` | `MEGA80` |
| **DEEP80**, a torchlit dungeon roguelike | `deep80.txt` | `DEEP80` |
| [**CFFIX**](#cffix), a fix for CompactFlash disk errors | `cffix.txt` | `CFFIX` |
| [**CFTEST**](#cftest), a read-only CompactFlash checker | `cftest.txt` | `CFTEST` |

## What you need

- An RC2014 running CP/M 2.2, with `DOWNLOAD.COM` on drive A:
- **PuTTY**, set to UTF-8 (Window > Translation), with an 80x24 window
- About 85K of disk space for the three big ones

They were written for, and tested on, an RC2014 Pro at 7.37MHz with a 115200 baud serial link. Other speeds will change how they feel. Other terminals may work, but MEGA80 relies on PuTTY's palette commands, and VOID80 uses them too.

## Installing

1. In PuTTY, switch to the drive you want the program on, for example `B:`. Stay in user 0.
2. Open the `.txt` file in Notepad, select everything and copy it.
3. Right-click in PuTTY to paste, and wait for the prompt to come back.
4. Type the program's name.

Each one loads into memory once and never writes to your disk.

**Getting `Bdos Err` messages, files that come out damaged, or odd resets while copying?** Try [CFFIX](#cffix).

---

## VOID80

![VOID80](VOID80%20-%20Space%20Trader.gif)

Trade between twelve star systems, fight off pirates, upgrade your ship and find out why the lamp at the end of the chart went dark. The ships are solid, shaded 3D, calculated live by the Z80.

| Key | Action |
|---|---|
| Arrows or WASD | Roll, dive and climb. Up dives, like a flight stick |
| Z / X | Rudder, for fine aiming |
| + / - | Speed |
| Space | Fire lasers. Watch the heat |
| M | Homing missile |
| G, then H | Choose a star, then jump to it |
| F | Skip ahead when nobody is near |
| C | Docking computer, if you have bought one |
| P / Q | Pause / quit |

**To dock:** the station turns its yellow bay towards you. Slow to half speed or less and fly straight in.

**To save:** choose Save Code while docked and note the 12 characters. Press C on the title screen to carry on from there.

**Getting started:** buy grain at Arden and sell it at Brack. There is a flying lesson on the docked screen.

## MEGA80

![MEGA80](Megademo.gif)

Six scenes: title, tunnel, plasma, fire, waterfall and a spinning crystal. The first five are each drawn once, then animated by changing only the terminal's 16 palette colours. That takes about 160 bytes a frame instead of redrawing the whole screen.

| Key | Action |
|---|---|
| Space | Next scene |
| + / - | Faster / slower |
| R | Reverse |
| D | Chunkier graphics, if the blocks don't display properly |
| Q | Quit |

## DEEP80

![DEEP80](Deep80%20Rogue.gif)

The lost EPROM is on level 8. Go and get it. The dungeon is new every time, and you only see what your torch reaches.

| Key | Action |
|---|---|
| Arrows or hjkl | Move and attack |
| y u b n | Move diagonally |
| > | Go down stairs |
| p / r | Drink a potion / read a scroll |
| . or Space | Rest a turn |
| ? / X | Help / give up |

Letter keys are lower case, apart from X.

## CFFIX

The RC2014's CP/M asks the CompactFlash card for data, waits for it to stop being busy, and then reads. Some cards, or modules, now and then say they aren't busy slightly **before** the data is ready. CP/M then reads rubbish without noticing. If that happens while it is updating a directory, the rubbish can be saved. It never checks the card's error signal either.

CFFIX replaces those few routines in memory. CP/M then waits until the data is really there, checks every read and write, and tries up to five times. If it still can't do it, you get a proper `Bad Sector` error.

- Run `CFFIX` **once each time you turn on or reset.** It doesn't change the card, and takes no memory from your programs
- Run it again to see what it has caught:

```
Already on. Since it was started:

4 times the card answered too early (the old code would have got rubbish)
0 reads or writes were tried again
0 could not be done at all
```

It knows the usual RC2014 CP/M 2.2, for both the SIO/2 and the 68B50 serial boards. If it doesn't recognise yours, it says so and changes nothing. It can't repair files that are already damaged, so copy those again. It isn't for RomWBW, which has its own disk code.

That example is from a real RC2014 Pro with a version 2.1 CompactFlash module and a 4GB Transcend card. In an emulated RC2014 with a card made to misbehave very often, copying files with PIP spoiled 14 out of 15 of them. With CFFIX, all 15 were right.

## CFTEST

Checks the wiring, the card, and the directory of every drive, and shows how often the card answered too early. It never writes to the card.

| Type | |
|---|---|
| `CFTEST` | Test the card and list its drives |
| `CFTEST C:` | List the files on drive C: |
| `CFTEST C: S` | Read every part of drive C:. It takes a minute or two |

---

## Optional: the Digital I/O board

VOID80 and MEGA80 also use the RC2014 Digital I/O board if one is fitted on port 0. Neither game needs it.

| Button | VOID80 | MEGA80 |
|---|---|---|
| 1 / 2 | Roll left / right | Slower / faster |
| 3 | Dive | Reverse |
| 4 | Climb | |
| 5 / 6 | Slower / faster | |
| 7 | Missile | |
| 8 | Fire | Next scene |

In VOID80 the lights show energy and laser heat, and they all flash when a pirate has you in its sights.

## Source

`source` has the assembler for CFFIX and CFTEST. `python source/build.py` rebuilds both paste files, and needs only Python 3.

Got a MicroBeast as well? [MicroBeast-Stuff](https://github.com/prefim/Microbeast-Stuff) has versions of the games and CFTEST, and a driver that lets it share this card.

## Credits

Designed and tested by Mat Recardo on a hand-built RC2014 Pro. Code written with Claude, by Anthropic.
