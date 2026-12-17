"""Command-line voice cloning: python clone_cli.py --sample me.wav --script script.txt --out voiceover.wav"""
import argparse
import os
import shutil

import voice_engine as ve


def main():
    p = argparse.ArgumentParser(description="Generate a voiceover in your own cloned voice.")
    p.add_argument("--sample", required=True, help="10-60 s recording of your own voice")
    p.add_argument("--script", required=True, help="text file with what the voice should say")
    p.add_argument("--out", default="voiceover.wav", help="output WAV path (an .srt is written next to it)")
    p.add_argument("--energy", type=float, default=0.7, help="expressiveness, 0.25-1.5")
    p.add_argument("--pace", type=float, default=0.4, help="pacing, 0.2-0.8 (lower = livelier)")
    p.add_argument("--fix", action="append", default=[], help='pronunciation fix, e.g. "Geetika = Geethikaa"')
    p.add_argument("--no-studio", action="store_true", help="skip the studio enhancement")
    a = p.parse_args()

    with open(a.script, encoding="utf-8") as f:
        script = f.read()
    print("I confirm this is my own voice, or I have the speaker's clear permission to clone it.")
    wav, srt, secs = ve.clone_and_speak(a.sample, script, energy=a.energy, pace=a.pace,
                                        pronunciations="\n".join(a.fix), studio=not a.no_studio)
    shutil.copy(wav, a.out)
    srt_path = os.path.splitext(a.out)[0] + ".srt"
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt)
    print(f"Done: {a.out} ({secs} s) and {srt_path}")


if __name__ == "__main__":
    main()
