import subprocess, tempfile, os, sys

WHISPER = "/home/ae/.local/bin/whisper"
MODEL = "base"

def handle_voice(args, **kw):
    print("Listening (5s)...")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        wav = f.name
    subprocess.run(["arecord", "-d", "5", "-f", "S16_LE", "-r", "16000", wav], check=True)
    res = subprocess.run([WHISPER, wav, "--model", MODEL, "--output_format", "txt"], capture_output=True, text=True)
    os.unlink(wav)
    text = res.stdout.strip()
    if text:
        print("Transcribed:", text)
        return text
    return "no speech detected"

# Hermes skill registration (if supported)
if __name__ == "__main__":
    print(handle_voice([]))
