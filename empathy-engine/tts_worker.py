"""
Standalone TTS worker – runs in a subprocess to avoid COM threading issues.
Usage: python tts_worker.py <output_path> <rate> <volume> <text>
"""

import sys
import pyttsx3


def main():
    if len(sys.argv) < 5:
        print("Usage: tts_worker.py <output_path> <rate> <volume> <text>", file=sys.stderr)
        sys.exit(1)

    output_path = sys.argv[1]
    rate = int(sys.argv[2])
    volume = float(sys.argv[3])
    text = " ".join(sys.argv[4:])

    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    engine.setProperty("volume", volume)

    voices = engine.getProperty("voices")
    if len(voices) > 1:
        engine.setProperty("voice", voices[1].id)

    engine.save_to_file(text, output_path)
    engine.runAndWait()
    engine.stop()


if __name__ == "__main__":
    main()
