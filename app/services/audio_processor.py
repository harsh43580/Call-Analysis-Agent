import os
from typing import List, Tuple, Union
from agents.file_agent import FileAgent
from handlers.downloader import download_audio
from services.transcription import transcribe_audio, handle_transcription
from agents.call_filter_agent import is_call_valid, detect_industry
from agents.enhancement_agent import enhance_audio
from services.guardrails import check_toxicity
from shutil import copy2
from handlers.downloader import create_meaningful_filename  # Assuming import from your filename code
from services.analyzer import analyze_call


# Helper function for transcript filename generation
def get_transcript_filename(audio_path: str) -> str:
    base = os.path.splitext(os.path.basename(audio_path))[0]
    return base + "_transcript.txt"

# Single-item operations


def detect_audio_columns(df) -> List[str]:
    agent = FileAgent()
    return agent.detect_audio_columns(df)


def download_audio_file(source: Union[str, dict], output_path: str) -> bool:
    return download_audio(source, output_path)


def save_raw_audio_file(input_path: str) -> str:
    os.makedirs("downloads/raw", exist_ok=True)
    filename = os.path.basename(input_path)
    dest_path = os.path.join("downloads/raw", filename)
    if not os.path.exists(dest_path):
        copy2(input_path, dest_path)
    return dest_path


def validate_call(audio_path: str) -> Tuple[bool, str]:
    return is_call_valid(audio_path)


def enhance_audio_file(input_path: str, output_dir: str = "downloads/enhanced") -> str:
    return enhance_audio(input_path, output_dir)


def transcribe_audio_file(audio_path: str) -> str:
    return transcribe_audio(audio_path)


def check_toxicity_text(text: str, threshold: float = 0.7) -> bool:
    return check_toxicity(text, threshold)


def detect_industry_from_text(text: str) -> str:
    return detect_industry(text)


def save_transcript(text: str, enhanced_audio_path: str) -> str:
    os.makedirs("downloads/transcripts", exist_ok=True)
    transcript_filename = get_transcript_filename(enhanced_audio_path)
    transcript_path = os.path.join("downloads/transcripts", transcript_filename)
    with open(transcript_path, "w", encoding="utf-8") as f:
        f.write(text)
    return transcript_path

def check_transcript_exists(enhanced_audio_path: str) -> bool:
    transcript_filename = get_transcript_filename(enhanced_audio_path)
    transcript_path = os.path.join("downloads/transcripts", transcript_filename)
    return os.path.exists(transcript_path)


def handle_full_transcription(uploaded_file, guardrails_threshold: float = 0.7) -> Tuple[str, str, bool, str]:
    return handle_transcription(uploaded_file, guardrails_threshold)


# Bulk operations redefined to accept dataframe and audio column for meaningful filenames


def bulk_download_audio(df, audio_column: str, output_dir: str) -> List[Tuple[str, bool]]:
    os.makedirs(output_dir, exist_ok=True)
    results = []
    for idx, row in df.iterrows():
        audio_src = row[audio_column]
        filename = create_meaningful_filename(row, idx)
        output_path = os.path.join(output_dir, filename)
        try:
            success = download_audio_file(audio_src, output_path)
            results.append((output_path, success))
        except Exception as e:
            results.append((str(e), False))
    return results


def bulk_validate_calls(df, audio_column: str, input_dir: str) -> List[Tuple[str, bool, str]]:
    results = []
    for idx, row in df.iterrows():
        filename = create_meaningful_filename(row, idx)
        audio_path = os.path.join(input_dir, filename)
        try:
            valid, msg = validate_call(audio_path)
            results.append((audio_path, valid, msg))
        except Exception as e:
            results.append((audio_path, False, str(e)))
    return results


def bulk_enhance_audio(df, audio_column: str, input_dir: str, output_dir: str = "downloads/enhanced") -> List[Tuple[str, str]]:
    os.makedirs(output_dir, exist_ok=True)
    results = []
    for idx, row in df.iterrows():
        filename = create_meaningful_filename(row, idx)
        input_path = os.path.join(input_dir, filename)
        try:
            enhanced_path = enhance_audio_file(input_path, output_dir)
            results.append((input_path, enhanced_path))
        except Exception as e:
            results.append((input_path, str(e)))
    return results


def bulk_transcribe_audio(df, audio_column: str, input_dir: str) -> List[Tuple[str, str]]:
    results = []
    for idx, row in df.iterrows():
        filename = create_meaningful_filename(row, idx)
        enhanced_filename = filename.replace(".wav", "_enhanced.wav")
        audio_path = os.path.join(input_dir, enhanced_filename)
        try:
            transcript = transcribe_audio_file(audio_path)
            results.append((audio_path, transcript))
        except Exception as e:
            results.append((audio_path, str(e)))
    return results


def bulk_check_toxicity(texts: List[str], threshold: float = 0.7) -> List[Tuple[str, bool]]:
    results = []
    for text in texts:
        try:
            flagged = check_toxicity_text(text, threshold)
            results.append((text, flagged))
        except Exception:
            results.append((text, False))  # Fail-safe no flag on error
    return results


def bulk_detect_industry(texts: List[str]) -> List[Tuple[str, str]]:
    results = []
    for text in texts:
        try:
            industry = detect_industry_from_text(text)
            results.append((text, industry))
        except Exception:
            results.append((text, "Unknown"))
    return results


def bulk_save_transcripts(transcripts: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
    saved_paths = []
    for transcript, enhanced_audio_path in transcripts:
        try:
            path = save_transcript(transcript, enhanced_audio_path)
            saved_paths.append((enhanced_audio_path, path))
        except Exception as e:
            saved_paths.append((enhanced_audio_path, str(e)))
    return saved_paths

def bulk_process_calls_analysis(transcripts: List[str], threshold: float = 0.7) -> List[Tuple[str, bool, str, str]]:
    """
    Runs toxicity check, industry detection, and call analysis on a list of transcripts.

    Returns list of tuples:
    (transcript_text, toxicity_flagged, detected_industry, analysis_path_or_error)
    """
    results = []
    toxicity_results = bulk_check_toxicity(transcripts, threshold)
    industry_results = bulk_detect_industry(transcripts)

    # Unpack the texts with their toxicity and industry results
    for i, transcript in enumerate(transcripts):
        flagged = toxicity_results[i][1]
        industry = industry_results[i][1]

        try:
            _, analysis_path = analyze_call(transcript, industry)
        except Exception as e:
            analysis_path = f"Analysis failed: {e}"

        results.append((transcript, flagged, industry, analysis_path))
    return results

