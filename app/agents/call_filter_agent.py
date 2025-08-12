# call_filter_agent.py

import os
from typing import Tuple
from pydub import AudioSegment
from pydub.silence import detect_silence

# Sample industry keywords map
INDUSTRY_KEYWORDS = {
    "Healthcare": ["doctor", "patient", "medicine", "appointment", "clinic", "hospital"],
    "Finance": ["loan", "bank", "account", "interest", "debit", "credit", "transaction"],
    "Education": ["student", "university", "exam", "course", "enrollment", "college", "syllabus"],
    "Corporate": ["client", "meeting", "project", "deadline", "software", "deployment", "interview"],
    "Retail": ["order", "refund", "product", "delivery", "cart", "purchase", "exchange"]
}


def is_call_valid(audio_path: str, min_duration_sec: int = 5, max_silence_ratio: float = 0.6) -> Tuple[bool, str]:
    """
    Checks for call usability based on duration and silence.
    """
    try:
        audio = AudioSegment.from_wav(audio_path)
        duration_seconds = len(audio) / 1000

        if duration_seconds < min_duration_sec:
            return False, f"⛔ Call too short: {duration_seconds:.2f}s"

        silences = detect_silence(audio, min_silence_len=500, silence_thresh=-40)
        total_silence = sum((end - start) for start, end in silences) / 1000
        silence_ratio = total_silence / duration_seconds

        if silence_ratio > max_silence_ratio:
            return False, f"🤐 Too much silence ({silence_ratio:.2%}) in the call"

        return True, "✅ Call is valid and usable"

    except Exception as e:
        return False, f"❌ Error during call validation: {e}"


def detect_industry(transcript: str) -> str:
    """
    Detects the most likely industry from transcript using keyword matching.
    """
    transcript_lower = transcript.lower()
    industry_scores = {}

    for industry, keywords in INDUSTRY_KEYWORDS.items():
        score = sum(1 for word in keywords if word in transcript_lower)
        if score:
            industry_scores[industry] = score

    if not industry_scores:
        return "Unknown 🤷‍♂️"

    return max(industry_scores, key=industry_scores.get)
