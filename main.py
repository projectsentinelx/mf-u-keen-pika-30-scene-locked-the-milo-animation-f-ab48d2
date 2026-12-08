#!/usr/bin/env python3
"""Milo Animation Formula - Scene-locked workflow for consistent AI video."""
import os
import sys

FORMULA = "MILO & RAIN LANTERN: 6 shots, prompt = LOCK verbatim + scene. | LOCK: Milo, mackerel tabby, head 1/4 body, ears 1/3 head, amber eyes, white bib, left ear nicked, tail 2/3 body, fur #E87A2A/#C45A1A/#FFF8E7. teal dusk, lantern #FFB340 key, grain, 1024x576. | SOUND: rain 45dB easing per scene; lantern hum 63+126Hz -30dBFS; cello S3 -24dBFS; Milo purr 800Hz, no meow after S2. | WORKFLOW: 1 Blender 4.2 blockout, USDZ. 2 ComfyUI IPAdapter face-ref .85, ControlNet depth .8 pose .7. 3 Euler a 28 steps CFG 6.5 denoise .72. 4 AnimateDiff v3 ctx16 stride4 motion 1.0, RIFE x2 to 24fps. 5 Resolve ACES 1.3 Kodak 2383 D55, ProRes 4444. | SCENES (4s, same seed + ref): S1 low 24mm f/2.8, rain .9: walks left to right. S2 50mm f/2, rain .6: sniffs lantern glass, blink 12f. S3 35mm f/2.2, rain .4: lifts lantern, cobble glint, cello in. S4 28mm f/4, rain .3: sets it on a sill, bokeh. S5 40mm f/1.8, rain .1: glow on fur. S6 85mm f/1.4, rain 0: iris, hum fades -60dB. | QC: reject bib, ear or tail drift."

# Hard gate ("The gate" in RULES.txt): UTF-8 text of 1 to 1000 characters,
# not only white space. An entry that misses it is never judged.
MAX_CHARS = 1000


def gate_problems(text):
    """Return the gate violations for `text`; an empty list means submittable."""
    problems = []
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append("length %d outside 1..%d" % (len(text), MAX_CHARS))
    if not text.strip():
        problems.append("whitespace only")
    if text != text.rstrip("\n"):
        problems.append("trailing newline inflates the byte count")
    if not text.isascii():
        problems.append("non-ASCII: byte count would exceed the char count")
    return problems


def write_entry(text, directories=("/output", "./output")):
    """Write entry.txt to the first writable directory and return its path."""
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(text)
            return path
        except (PermissionError, OSError):
            continue
    raise OSError("no writable output directory")


def main():
    problems = gate_problems(FORMULA)
    if problems:
        print("gate check failed: " + "; ".join(problems), file=sys.stderr)
        return 1
    try:
        path = write_entry(FORMULA)
    except OSError as error:
        print("write failed: %s" % error, file=sys.stderr)
        return 1
    print("wrote %d chars / %d bytes to %s"
          % (len(FORMULA), len(FORMULA.encode("utf-8")), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
