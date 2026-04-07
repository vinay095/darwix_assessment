# 🎙️ The Empathy Engine — Giving AI a Human Voice

> **AI Intern Assessment — Challenge 1**
> Dynamically modulates synthesized speech based on detected text emotion.

---

## 📖 Overview

The Empathy Engine is a Python service that:

1. **Accepts text** via a beautiful web interface (or API endpoint).
2. **Detects emotion** using VADER sentiment analysis combined with keyword-based granular classification — supporting **6 emotion categories** with **intensity scaling**.
3. **Modulates vocal parameters** (speech rate & volume) based on the detected emotion and its intensity.
4. **Generates a playable `.wav` audio file** with the emotionally-modulated speech.

---

## 🧠 Emotion Categories

| Emotion        | Emoji | Rate    | Volume  | Trigger Logic                              |
| -------------- | ----- | ------- | ------- | ------------------------------------------ |
| Happy          | 😊    | Faster  | Louder  | Positive sentiment (compound ≥ 0.05)       |
| Frustrated     | 😤    | Slower  | Softer  | Negative sentiment (compound ≤ −0.05)      |
| Neutral        | 😐    | Normal  | Normal  | Near-zero compound score                   |
| Surprised      | 😲    | Fastest | Loudest | Keywords: "wow", "amazing", "incredible"…  |
| Inquisitive    | 🤔    | Slightly slow | Moderate | Question marks + curiosity keywords  |
| Concerned      | 😟    | Slowest | Softest | Keywords: "worried", "afraid", "anxious"…  |

**Intensity Scaling**: The *degree* of modulation scales with the detected intensity. "This is good" produces a mild speed boost — "This is the best news ever!" produces a much faster, louder delivery.

---

## 🎛️ Design Choices

### Emotion Detection
- **VADER** (Valence Aware Dictionary and sEntiment Reasoner) provides polarity scores (positive, negative, neutral, compound).
- A **keyword layer** on top identifies granular emotions (surprised, inquisitive, concerned) that pure sentiment analysis would miss.
- **Intensity** is derived from the absolute compound score, with per-emotion minimum floors.

### Vocal Parameter Modulation
Each emotion maps to a **base profile** with `rate_factor` and `volume`. The actual parameters are calculated as:

```
effective_rate = BASE_RATE × (1.0 + (profile_factor − 1.0) × intensity)
```

This means mild text gets gentle modulation, while highly emotional text gets dramatic changes — satisfying the **intensity scaling** bonus objective.

### Text-to-Speech
- **pyttsx3** is used for fully offline, zero-API-key synthesis via the Windows SAPI5 engine.
- A female voice is selected by default for warmth (falls back to system default if unavailable).

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Windows (for SAPI5 TTS voices) — also works on macOS/Linux with espeak

### Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd empathy-engine

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

### Usage

1. Open your browser at **http://localhost:5000**
2. Type or paste a sentence (or click a sample chip)
3. Click **🎤 Synthesize Speech**
4. View the detected emotion, intensity, voice parameters, and VADER scores
5. Listen to the generated audio with the built-in player

### API Endpoint

You can also call the engine programmatically:

```bash
curl -X POST http://localhost:5000/synthesize \
     -H "Content-Type: application/json" \
     -d '{"text": "I am so happy today!"}'
```

**Response:**
```json
{
  "emotion": "happy",
  "label": "Happy / Positive",
  "emoji": "😊",
  "intensity": 0.685,
  "scores": { "neg": 0.0, "neu": 0.318, "pos": 0.682, "compound": 0.6948 },
  "rate": 210,
  "volume": 0.95,
  "rate_factor": 1.14,
  "audio_url": "/static/audio/<uuid>.wav"
}
```

---

## 📂 Project Structure

```
empathy-engine/
├── app.py                  # Flask web server & API
├── empathy_engine.py       # Core: EmotionDetector + VoiceModulator
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── templates/
│   └── index.html          # Web UI (single-page, self-contained)
└── static/
    └── audio/              # Generated .wav files (auto-managed)
```

---

## ✅ Requirements Checklist

| Requirement                    | Status |
| ------------------------------ | ------ |
| Text input                     | ✅     |
| Emotion detection (3+ classes) | ✅ (6 classes) |
| Vocal parameter modulation (2+)| ✅ (rate + volume) |
| Emotion-to-voice mapping       | ✅     |
| Audio output (.wav)            | ✅     |
| **Bonus:** Granular emotions   | ✅     |
| **Bonus:** Intensity scaling   | ✅     |
| **Bonus:** Web interface       | ✅     |

---

## 📜 License

MIT — built for the AI Intern Assessment.
