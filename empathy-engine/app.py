"""
The Empathy Engine – Flask Web Application
Provides a web UI and API for emotion-aware text-to-speech synthesis.
"""

import os
import glob
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
from empathy_engine import EmpathyEngine

app = Flask(__name__)
engine = EmpathyEngine()

AUDIO_DIR = os.path.join("static", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)


def _cleanup_old_audio(max_files: int = 50):
    """Remove oldest audio files when the folder exceeds *max_files*."""
    files = sorted(glob.glob(os.path.join(AUDIO_DIR, "*.wav")), key=os.path.getmtime)
    while len(files) > max_files:
        os.remove(files.pop(0))


# ── Routes ──────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/synthesize", methods=["POST"])
def synthesize():
    """
    Accept JSON  { "text": "..." }
    Return JSON with emotion data, voice parameters, and audio URL.
    """
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()

    if not text:
        return jsonify({"error": "Please provide some text."}), 400
    if len(text) > 2000:
        return jsonify({"error": "Text must be under 2 000 characters."}), 400

    result = engine.process(text)
    _cleanup_old_audio()

    return jsonify({
        "emotion":     result["emotion"],
        "label":       result["label"],
        "emoji":       result["emoji"],
        "intensity":   result["intensity"],
        "scores":      result["scores"],
        "rate":        result["rate"],
        "volume":      result["volume"],
        "rate_factor": result["rate_factor"],
        "audio_url":   f"/static/audio/{result['filename']}",
    })


@app.route("/static/audio/<path:filename>")
def serve_audio(filename):
    return send_from_directory(AUDIO_DIR, filename)


# ── Entry point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🎙  The Empathy Engine is running at  http://localhost:5000\n")
    app.run(debug=True, port=5000)
