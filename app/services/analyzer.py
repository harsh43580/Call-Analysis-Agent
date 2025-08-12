import os
from datetime import datetime
from dotenv import load_dotenv
from google import genai  # pip install google-genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise EnvironmentError("GEMINI_API_KEY not found in environment variables.")

MODEL_NAME = "models/gemini-1.5-flash"
client = genai.Client(api_key=GEMINI_API_KEY)

def analyze_call(transcribed_text: str, industry: str = None) -> tuple[str, str]:
    """
    Uses Gemini to analyze the transcribed call.
    Returns (analysis_text, saved_file_path)
    """
    try:
        # Prompt for Gemini
        prompt = f"""
You are an AI call analysis assistant. Analyze the following transcript of a customer call.

Transcript:
\"\"\"
{transcribed_text}
\"\"\"

Provide a structured analysis with these sections:
1. Call Summary
2. Customer Intent
3. Tone of Conversation (Positive, Neutral, Negative)
4. Key Action Items
5. Suggestions to Improve Future Calls

{"Context: The industry is " + industry if industry else ""}

Respond in clean markdown format.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt]  # <-- Fixed: pass list of strings, not dicts
        )

        analysis = getattr(response, "text", "").strip()

        # Save the analysis to downloads/analysis/
        os.makedirs("downloads/analysis", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"analysis_{industry or 'general'}_{timestamp}.md"
        save_path = os.path.join("downloads/analysis", filename)

        with open(save_path, "w", encoding="utf-8") as f:
            f.write(analysis)

        return analysis, save_path

    except Exception as e:
        raise RuntimeError(f"Gemini analysis failed: {e}")
