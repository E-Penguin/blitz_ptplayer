# Blitz Basic library 48 – PaulaFrame (experimental)

Independent AI-assisted branch based on the Blitz wrapper and blitz.i from
[v2025.10.23](https://github.com/E-Penguin/blitz_ptplayer/releases/tag/v2025.10.23).
Keep separate from main. This tree contains no PTPlayer replay engine.

## Build

Extract [PaulaFrame 0.2.1](https://aminet.net/package/mus/play/pfplayer) separately.
Use Python 3.9+ and vasmm68k_mot on PATH (or pass --vasm with its absolute path).
Point the commands at the folder containing objects/ and REFERENCE.txt.

    python build.py /path/to/pfplayer --check
    python build.py /path/to/pfplayer

The check validates both input hashes, Hunk layout and required exports only.
The build uses the ptplayerklang variants for closer effect compatibility.
Each has one self-contained CODE hunk. build.py emits its bytes and public
labels into a temporary player.i, so vasm handles Blitz header and references
in one assembly. No linker needed. Recheck the ABI and format before updating
hashes for any future version. See the upstream LICENSE.txt for redistribution.

## Use and test

Install only one library 48 in a separate Blitz test setup, replacing the old
library and rebuilding blitzlibs. Keep a backup of your existing installation.

* pfplayer.obj uses MTInstall PAL (true for PAL, false for NTSC).
* pfplayer_oscompat.obj uses success.l = MTInstall. Stop on zero.
  The wrapper skips removal after failure and guards repeated removal.

Command order follows the tagged wrapper. **MTSetSongEnd is a no-op** to
preserve its token. PaulaFrame has no song-end flag. Programs relying on
automatic stopping need changes. Use MTEnd for explicit stop.

Before release, test both builds in Blitz with a known module in chip RAM.
Check bank and pointer MTInit, MTPlay and MTIsEnabled, E8, effects, volume,
masking, MTEnd, manual removal followed by exit, and exit without removal.
Test OS installation with audio resources busy. Check a 68000 and a machine
with relocated VBR. Assembly and Amiga runtime validation are pending.
