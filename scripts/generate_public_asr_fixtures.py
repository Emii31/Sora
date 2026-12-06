"""Generate public synthetic recognition fixtures; never record or play audio."""
import argparse
from array import array
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave


SENTENCES = [
    "What should we do tomorrow?",
    "Could you bring me a glass of water?",
    "Save a note titled Shopping saying buy green tea.",
    "Read my note titled Shopping.",
    "I had a long day and I need a little encouragement.",
    "Please do not send that message.",
    "Cancel the reminder, not the note.",
    "No.",
    "Stop.",
    "Cancel.",
    "Do not delete anything.",
    "Remind me to drink water in ten minutes.",
    "What is my favorite color?",
    "My favorite color is blue.",
    "Keep the shopping note and delete the empty one.",
    "I do not want to make a phone call.",
    "Show me the reminder before changing it.",
    "Could you tell me a short story about a little fox?",
    "I am feeling a little sad today.",
    "Please speak more slowly so I can understand you.",
    "Tomorrow I want to study, make some tea, and take a short walk.",
    "Do not set an alarm. I only asked what time it is.",
    "Is there anything we planned for this afternoon?",
    "I cannot find my keys. Could you help me think?",
]


def generate(output: Path):
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    cases = [(text, 1.0) for text in SENTENCES]
    cases += [(SENTENCES[i], 0.03) for i in (0, 2, 5, 16)]
    with tempfile.TemporaryDirectory(prefix="sora-public-espeak-") as temp:
        for index, (text, gain) in enumerate(cases):
            wav = Path(temp) / "public.wav"
            voice = "en-us" if index % 2 == 0 else "en-us+f3"
            subprocess.run(["espeak-ng", "-v", voice, "-s", str(155 if index % 3 == 0 else 175), "-w", str(wav), text], check=True)
            with wave.open(str(wav), "rb") as source:
                assert source.getnchannels() == 1 and source.getsampwidth() == 2
                rate = source.getframerate()
                samples = array("h", source.readframes(source.getnframes()))
            if sys.byteorder != "little":
                samples.byteswap()
            converted = array("h", [0] * 7200)
            for j in range(int(len(samples) * 16000 / rate)):
                position = j * rate / 16000
                left = min(int(position), len(samples) - 1)
                right = min(left + 1, len(samples) - 1)
                value = round((samples[left] + (samples[right] - samples[left]) * (position - left)) * gain)
                converted.append(max(-32768, min(32767, value)))
            converted.extend([0] * 10400)
            assert 4800 <= len(converted) * 2 <= 320000, "Fixture exceeds production capture bound"
            if sys.byteorder != "little":
                converted.byteswap()
            name = f"window-public-{index}.pcm"
            (output / name).write_bytes(converted.tobytes())
            rows.append({"id": f"public_{index}", "file": name, "text": text, "synthetic_gain": gain, "voice": voice})
    (output / "public-window-fixtures.json").write_text(json.dumps({"synthetic_only": True, "sample_rate": 16000, "cases": rows}, indent=2) + "\n")
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print("Generated public synthetic cases:", generate(parser.parse_args().output))
