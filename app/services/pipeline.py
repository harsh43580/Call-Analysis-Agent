import os
import tempfile
from agents.file_agent import FileAgent
from app.handlers.downloader import download_audio
from transcription import transcribe_audio
from guardrails import validate_transcription
from json_output import save_json
from helper import sanitize_filename
from enhancement import enhance_audio  # assume this wraps ffmpeg/noisereduce/pydub

def process_file_pipeline(file_path, output_dir="output_data"):
    """
    Main pipeline function to:
    - Detect audio columns
    - Download or extract audio
    - Enhance and transcribe audio
    - Apply guardrails
    - Save output as JSON
    """

    agent = FileAgent(file_path)
    df = agent.get_dataframe()
    audio_dict = agent.detect_audio()

    if not audio_dict:
        print("🫥 No audio found in the file.")
        return

    all_results = []

    os.makedirs(output_dir, exist_ok=True)

    for col, audio_list in audio_dict.items():
        for i, audio_src in enumerate(audio_list):
            try:
                # Step 1: Download or extract audio file
                filename = sanitize_filename(f"{col}_{i}")
                raw_audio_path = os.path.join(tempfile.gettempdir(), f"{filename}.wav")
                
                if audio_src.startswith("http"):
                    download_audio(audio_src, raw_audio_path)
                elif audio_src.startswith("data:audio"):
                    from downloader import save_base64_audio
                    save_base64_audio(audio_src, raw_audio_path)
                else:
                    print(f"❗Unsupported audio format: {audio_src}")
                    continue

                # Step 2: Enhance audio
                enhanced_path = os.path.join(tempfile.gettempdir(), f"enhanced_{filename}.wav")
                enhance_audio(raw_audio_path, enhanced_path)

                # Step 3: Transcribe
                transcription = transcribe_audio(enhanced_path)

                # Step 4: Guardrails
                passed, flagged_reason = validate_transcription(transcription)

                result = {
                    "original_source": audio_src,
                    "transcription": transcription,
                    "safe": passed,
                    "flag_reason": flagged_reason if not passed else None,
                }

                all_results.append(result)

            except Exception as e:
                print(f"⚠️ Error processing audio {audio_src[:50]}...: {e}")

    # Step 5: Save all results
    save_path = os.path.join(output_dir, "processed_output.json")
    save_json(all_results, save_path)
    print(f"✅ All results saved to {save_path}")
