import io
import re
import wave
import speech_recognition as sr
from gtts import gTTS

FILLERS = ["um", "uh", "like", "you know", "basically", "actually", "kind of", "sort of"]


def transcribe(audio_file):
    audio_file.seek(0)
    r = sr.Recognizer()
    with sr.AudioFile(audio_file) as src:
        audio = r.record(src)
    try:
        return r.recognize_google(audio)
    except Exception:
        return ""


def duration_seconds(audio_file):
    audio_file.seek(0)
    with wave.open(audio_file) as w:
        return w.getnframes() / w.getframerate()


def speak(text):
    buf = io.BytesIO()
    gTTS(text).write_to_fp(buf)
    return buf.getvalue()


def delivery_stats(text, seconds):
    t = str(text).lower()
    words = len(t.split())
    fillers = sum(len(re.findall(rf"\b{re.escape(f)}\b", t)) for f in FILLERS)
    wpm = round(words / (seconds / 60)) if seconds > 0 else 0
    return {"wpm": wpm, "fillers": fillers, "words": words}