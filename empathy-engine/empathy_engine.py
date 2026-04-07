"""
The Empathy Engine - Core Module
Detects emotion from text and synthesizes expressive speech.
"""

import os
import re
import sys
import uuid
import subprocess
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


class EmotionDetector:
    """
    Detects emotion and intensity from input text using VADER sentiment
    analysis combined with keyword-based granular emotion classification.

    Supports 6 emotions: happy, frustrated, neutral, surprised, inquisitive, concerned.
    """

    # Keywords that signal specific granular emotions
    EMOTION_KEYWORDS = {
        "surprised": [
            "wow", "amazing", "incredible", "unbelievable", "shocking",
            "surprised", "unexpected", "astonishing", "mind-blowing",
            "whoa", "omg", "oh my", "no way", "can't believe",
        ],
        "inquisitive": [
            "wonder", "curious", "question", "explain", "understand",
            "clarify", "elaborate", "tell me", "how come", "any idea",
        ],
        "concerned": [
            "worried", "concern", "afraid", "fear", "anxious", "nervous",
            "trouble", "risk", "danger", "unfortunately", "problem",
            "issue", "alarming", "uneasy", "distressing",
        ],
    }

    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()

    def detect(self, text: str) -> dict:
        """
        Analyse *text* and return an emotion dict:
            {
                "emotion":   str,       # one of 6 categories
                "intensity": float,     # 0.0 – 1.0
                "scores":    dict,      # raw VADER scores
                "label":     str,       # human-friendly label
                "emoji":     str,
            }
        """
        scores = self.analyzer.polarity_scores(text)
        compound = scores["compound"]
        text_lower = text.lower()

        # --- Granular keyword checks (highest priority) -----------------

        # Inquisitive: questions or curiosity keywords
        if "?" in text:
            for kw in self.EMOTION_KEYWORDS["inquisitive"]:
                if kw in text_lower:
                    return self._result(
                        "inquisitive",
                        max(abs(compound), 0.5),
                        scores,
                    )
            # Generic question still counts
            if re.search(r"\b(who|what|when|where|why|how)\b", text_lower):
                return self._result("inquisitive", max(abs(compound), 0.45), scores)

        for kw in self.EMOTION_KEYWORDS["surprised"]:
            if kw in text_lower:
                return self._result("surprised", max(abs(compound), 0.6), scores)

        for kw in self.EMOTION_KEYWORDS["concerned"]:
            if kw in text_lower:
                return self._result("concerned", max(abs(compound), 0.5), scores)

        # --- Sentiment-based fallback -----------------------------------
        if compound >= 0.05:
            return self._result("happy", compound, scores)
        elif compound <= -0.05:
            return self._result("frustrated", abs(compound), scores)
        else:
            return self._result("neutral", 0.0, scores)

    # ---- helpers -------------------------------------------------------

    _META = {
        "happy":       ("Happy / Positive",  "😊"),
        "frustrated":  ("Frustrated / Negative", "😤"),
        "neutral":     ("Neutral",           "😐"),
        "surprised":   ("Surprised",         "😲"),
        "inquisitive": ("Inquisitive",       "🤔"),
        "concerned":   ("Concerned",         "😟"),
    }

    def _result(self, emotion: str, intensity: float, scores: dict) -> dict:
        label, emoji = self._META[emotion]
        return {
            "emotion":   emotion,
            "intensity": round(min(intensity, 1.0), 3),
            "scores":    scores,
            "label":     label,
            "emoji":     emoji,
        }


class VoiceModulator:
    """
    Maps detected emotion + intensity to vocal parameters
    (rate, volume) and synthesises speech via *pyttsx3*.
    """

    # Base vocal profiles per emotion.
    # Intensity scaling is applied on top of these.
    EMOTION_PROFILES = {
        "happy":       {"rate_factor": 1.20, "volume": 0.95},
        "frustrated":  {"rate_factor": 0.82, "volume": 0.80},
        "neutral":     {"rate_factor": 1.00, "volume": 0.90},
        "surprised":   {"rate_factor": 1.30, "volume": 1.00},
        "inquisitive": {"rate_factor": 0.92, "volume": 0.85},
        "concerned":   {"rate_factor": 0.78, "volume": 0.72},
    }

    BASE_RATE = 175          # words-per-minute baseline
    OUTPUT_DIR = os.path.join("static", "audio")

    def __init__(self, output_dir: str | None = None):
        self.output_dir = output_dir or self.OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)

    def synthesize(self, text: str, emotion_data: dict) -> dict:
        """
        Generate a WAV file with emotion-modulated vocal parameters.

        Returns a dict with file path info and the applied parameters.
        """
        emotion   = emotion_data["emotion"]
        intensity = emotion_data["intensity"]
        profile   = self.EMOTION_PROFILES.get(emotion, self.EMOTION_PROFILES["neutral"])

        # ---- Intensity-scaled parameter calculation --------------------
        scale = max(intensity, 0.30)
        rate_factor = 1.0 + (profile["rate_factor"] - 1.0) * scale
        rate = int(self.BASE_RATE * rate_factor)
        volume = profile["volume"]

        # ---- Generate audio via subprocess (avoids COM threading bugs) --
        filename = f"{uuid.uuid4().hex}.wav"
        filepath = os.path.join(self.output_dir, filename)

        worker = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tts_worker.py")
        result = subprocess.run(
            [sys.executable, worker, filepath, str(rate), str(volume), text],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            raise RuntimeError(f"TTS worker failed: {result.stderr}")

        return {
            "filepath":    filepath,
            "filename":    filename,
            "rate":        rate,
            "volume":      round(volume, 2),
            "rate_factor": round(rate_factor, 2),
            "emotion":     emotion,
            "intensity":   emotion_data["intensity"],
        }


class EmpathyEngine:
    """Facade that ties detection + modulation together."""

    def __init__(self):
        self.detector  = EmotionDetector()
        self.modulator = VoiceModulator()

    def process(self, text: str) -> dict:
        emotion_data = self.detector.detect(text)
        synth_data   = self.modulator.synthesize(text, emotion_data)
        return {**emotion_data, **synth_data}
