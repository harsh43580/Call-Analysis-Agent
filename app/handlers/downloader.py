import os
import re
import base64
import requests
from pathlib import Path

# ─── Filename Helpers ───────────────────────────────────────────────

def clean_filename_part(text: str) -> str:
    """Sanitize filename components: remove symbols, collapse spaces, etc."""
    text = re.sub(r'[<>:"/\\|?*]', '_', str(text))        # Replace illegal chars
    text = re.sub(r'\s+', '_', text)                      # Replace whitespace
    text = re.sub(r'_+', '_', text).strip('_')            # Collapse underscores
    return text or 'audio'


def create_meaningful_filename(row, idx: int, max_length=100) -> str:
    """Generates a readable filename from dataframe row or fallback."""
    filename_parts = []
    priority = ['customer_name', 'customer_number', 'call_date', 'date', 'phone', 'number', 'name']
    secondary = ['agent_name', 'agent', 'time', 'duration', 'status', 'id']

    if hasattr(row, 'index'):
        for col in row.index:
            col_name = str(col).lower().replace(' ', '_')
            if any(key in col_name for key in priority):
                value = str(row[col])[:30]
                if value.lower() not in ['nan', 'none', '']:
                    filename_parts.append(clean_filename_part(value))
        if len(filename_parts) < 2:
            for col in row.index:
                col_name = str(col).lower().replace(' ', '_')
                if any(key in col_name for key in secondary):
                    value = str(row[col])[:20]
                    if value.lower() not in ['nan', 'none', '']:
                        filename_parts.append(clean_filename_part(value))

    if not filename_parts:
        filename_parts.append(f"recording_{idx}")

    filename = "_".join(filename_parts[:3])[:max_length] + ".wav"
    return clean_filename_part(filename)


# ─── Audio Downloaders ──────────────────────────────────────────────

def download_audio_from_url(url: str, output_path: str) -> bool:
    """Downloads audio from a given URL and saves to file."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
        response = requests.get(url, timeout=30, stream=True, headers=headers)
        if response.ok:
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(8192):
                    f.write(chunk)
            print(f"[✅] Downloaded: {url} → {output_path}")
            return True
        else:
            raise ValueError(f"Status {response.status_code}")
    except Exception as e:
        raise RuntimeError(f"[❌] Failed to download from {url}: {e}")


def save_base64_audio(data_uri: str, output_path: str) -> bool:
    """Decodes base64 audio data and saves it."""
    try:
        header, encoded = data_uri.split(',', 1)
        audio_data = base64.b64decode(encoded)
        with open(output_path, 'wb') as f:
            f.write(audio_data)
        print(f"[✅] Saved base64 audio → {output_path}")
        return True
    except Exception as e:
        raise RuntimeError(f"[❌] Failed to decode base64 audio: {e}")


# ─── Dispatcher ─────────────────────────────────────────────────────

def download_audio(recording, output_path: str) -> bool:
    """
    Universal handler for audio retrieval:
    - Accepts direct links
    - Supports base64 blobs
    - Handles dicts with 'link', 'url', or 'src'
    """
    try:
        if isinstance(recording, dict):
            recording = recording.get("link") or recording.get("url") or recording.get("src")

        if isinstance(recording, str) and recording.startswith("data:audio"):
            return save_base64_audio(recording, output_path)

        elif isinstance(recording, str) and recording.startswith(("http://", "https://")):
            return download_audio_from_url(recording, output_path)

        else:
            raise ValueError("Unrecognized audio format or source.")

    except Exception as e:
        raise RuntimeError(f"[❌] Could not process recording: {e}")
