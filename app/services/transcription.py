import os
import tempfile
from fastapi import UploadFile
from typing import Tuple
from dotenv import load_dotenv
from google import genai   # pip install google-genai
from google.genai import types
from agents.enhancement_agent import enhance_audio
from services.guardrails import check_toxicity
from handlers.file_handler import save_raw_audio
from agents.call_filter_agent import is_call_valid, detect_industry

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise EnvironmentError("GEMINI_API_KEY not found in environment variables (.env)")

# Use Gemini 1.5 Flash model; correct name is "models/gemini-1.5-flash"
MODEL_NAME = "models/gemini-2.5-flash"

client = genai.Client(api_key=GEMINI_API_KEY)

def transcribe_audio(wav_path: str) -> str:
    """
    Transcribes the given WAV file using Gemini 1.5 Flash API.
    Returns the transcribed text.
    """
    try:
        with open(wav_path, "rb") as f:
            audio_bytes = f.read()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                "Transcribe this audio clip.",
                types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
            ]
        )
        transcript = getattr(response, "text", "")
        return transcript.strip()
    except Exception as e:
        raise RuntimeError(f"Gemini transcription error: {e}")

def handle_transcription(uploaded_file: UploadFile, guardrails_threshold: float = 0.7) -> Tuple[str, str, bool, str]:
    """
    Orchestrates saving the uploaded audio, enhancement, transcription, and toxicity check.
    Also checks call validity and detects industry if safe.
    Returns: (transcribed text or message, enhanced wav file path, is_flagged, industry or reason)
    """
    try:
        # Step 1: Save uploaded file to a temporary .wav file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_file.write(uploaded_file.file.read())
            audio_path = temp_file.name

        # ✅ Step 2: Save raw audio to downloads/raw
        raw_audio_path = save_raw_audio(audio_path)

        # ✅ Step 3: Check call validity (before enhancement)
        is_valid, validity_msg = is_call_valid(audio_path)
        if not is_valid:
            return validity_msg, "", True, "Invalid Call ❌"

        # ✅ Step 4: Enhance audio using enhancement agent
        enhanced_path = enhance_audio(raw_audio_path, output_dir="downloads/enhanced")

        print(f"Enhanced file path: {enhanced_path}")

        # ✅ Step 5: Transcribe the enhanced audio
        transcribed_text = transcribe_audio(enhanced_path)

        # ✅ Step 6: Check for toxicity
        is_flagged = check_toxicity(transcribed_text, threshold=guardrails_threshold)

        if is_flagged:
            return "🚫 The transcript contains unsafe content and cannot be processed.", enhanced_path, True, "Flagged by Guardrails"

        # ✅ Step 7: Detect industry from transcript
        industry = detect_industry(transcribed_text)

        # ✅ Step 8: Save transcript only if it's safe
        os.makedirs("downloads/transcripts", exist_ok=True)
        transcript_filename = os.path.splitext(os.path.basename(enhanced_path))[0] + "_transcript.txt"
        transcript_path = os.path.join("downloads/transcripts", transcript_filename)

        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(transcribed_text)

        return transcribed_text, enhanced_path, False, industry

    except Exception as e:
        raise RuntimeError(f"Transcription handling failed: {e}")
