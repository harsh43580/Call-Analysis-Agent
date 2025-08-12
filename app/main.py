import os
import streamlit as st
import pandas as pd
from services.audio_processor import (
    detect_audio_columns,
    download_audio_file,
    save_raw_audio_file,
    validate_call,
    enhance_audio_file,
    transcribe_audio_file,
    check_toxicity_text,
    detect_industry_from_text,
    save_transcript,
    bulk_download_audio,
    bulk_validate_calls,
    bulk_enhance_audio,
    bulk_transcribe_audio,
    bulk_check_toxicity,
    bulk_detect_industry,
    bulk_save_transcripts,
    bulk_process_calls_analysis,  # Ensure this is imported if you added it for combined processing
)

# Setup directories
RAW_DIR = "downloads/raw"
ENHANCED_DIR = "downloads/enhanced"
TRANSCRIPTS_DIR = "downloads/transcripts"

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(ENHANCED_DIR, exist_ok=True)
os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)

st.title("🎧 Voice Recording Analysis Bot")

# 1. Upload file & detect audio columns
uploaded_file = st.file_uploader("Upload Excel/CSV/JSON containing audio URLs", type=["xlsx", "xls", "csv", "json"])
if uploaded_file:
    try:
        if uploaded_file.name.endswith(("xlsx", "xls")):
            df = pd.read_excel(uploaded_file)
        elif uploaded_file.name.endswith("json"):
            df = pd.read_json(uploaded_file)
        else:
            df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.stop()

    audio_cols = detect_audio_columns(df)
    if not audio_cols:
        st.error("No audio columns detected.")
        st.stop()

    audio_col = st.selectbox("Select the audio column", audio_cols)
    df_audio = df[df[audio_col].notnull()]

    st.write(f"{len(df_audio)} recordings found.")

    # Selection UI for recordings
    selection_state = st.session_state.setdefault("selected_recordings", set())

    def toggle_all(selected: bool):
        if selected:
            selection_state.update(df_audio.index)
        else:
            selection_state.clear()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Select All"):
            toggle_all(True)
    with col2:
        if st.button("Deselect All"):
            toggle_all(False)

    for idx, row in df_audio.iterrows():
        checked = idx in selection_state
        val = st.checkbox(f"Row {idx} - {str(row[audio_col])[:40]}", value=checked, key=f"chk_{idx}")
        if val:
            selection_state.add(idx)
        else:
            selection_state.discard(idx)

    selected_indices = list(selection_state)
    if not selected_indices:
        st.info("Select recordings to process.")
        st.stop()

    selected_sources = df_audio.loc[selected_indices, audio_col].tolist()
    selected_df = df_audio.loc[selected_indices]

    # Provide buttons for bulk operations
    st.header("Bulk Operations on Selected Recordings")

    if st.button("Download Raw Audio for Selected"):
        results = bulk_download_audio(selected_df, audio_col, RAW_DIR)
        success_count = sum(1 for _, success in results if success)
        st.success(f"Downloaded {success_count} files to {RAW_DIR}")

    if st.button("Validate Selected Calls"):
        if not os.path.exists(RAW_DIR):
            st.error("No raw audio files found. Please download them first.")
            st.stop()
        validations = bulk_validate_calls(selected_df, audio_col, RAW_DIR)
        st.write(f"Validation results for {len(validations)} calls:")
        for path, valid, msg in validations:
            st.write(f"{os.path.basename(path)}: {'Valid' if valid else 'Invalid'} - {msg}")

    if st.button("Enhance Selected Audio"):
        if not os.path.exists(RAW_DIR):
            st.error("No raw audio files found. Please download them first.")
            st.stop()
        enhancements = bulk_enhance_audio(selected_df, audio_col, RAW_DIR, ENHANCED_DIR)
        st.write(f"Attempted to enhance {len(enhancements)} audio files:")
        enhanced_paths = []
        for raw, enhanced in enhancements:
            if os.path.exists(enhanced):
                st.write(f"Enhanced {os.path.basename(raw)} → {os.path.basename(enhanced)}")
                enhanced_paths.append(enhanced)
            else:
                st.write(f"Failed to enhance {os.path.basename(raw)}: {enhanced}")

    if st.button("Transcribe Selected Audio"):
        if not os.path.exists(ENHANCED_DIR):
            st.error("No enhanced audio files found. Please enhance them first.")
            st.stop()
        transcripts = bulk_transcribe_audio(selected_df, audio_col, ENHANCED_DIR)
        st.write(f"Transcribed {len(transcripts)} audio files:")
        for path, transcript in transcripts:
            if transcript:
                st.text_area(f"Transcription for {os.path.basename(path)}", transcript, height=150)
                save_transcript(transcript, path)

    if st.button("Check Toxicity on Transcripts"):
        transcripts_texts = []
        transcript_files = [f for f in os.listdir(TRANSCRIPTS_DIR) if f.endswith("_transcript.txt")]
        if not transcript_files:
            st.warning("No transcript files found in the transcripts directory.")
        else:
            for filename in transcript_files:
                path = os.path.join(TRANSCRIPTS_DIR, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        transcripts_texts.append(f.read())
                except Exception as e:
                    st.warning(f"Failed to read {filename}: {e}")

            if transcripts_texts:
                toxicity_results = bulk_check_toxicity(transcripts_texts)
                for text, flagged in toxicity_results:
                    st.write(f"Toxicity flagged: {flagged}")

    if st.button("Detect Industry on Transcripts"):
        transcripts_texts = []
        transcript_files = [f for f in os.listdir(TRANSCRIPTS_DIR) if f.endswith("_transcript.txt")]
        if not transcript_files:
            st.warning("No transcript files found in the transcripts directory.")
        else:
            for filename in transcript_files:
                path = os.path.join(TRANSCRIPTS_DIR, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        transcripts_texts.append(f.read())
                except Exception as e:
                    st.warning(f"Failed to read {filename}: {e}")

            if transcripts_texts:
                industry_results = bulk_detect_industry(transcripts_texts)
                for text, industry in industry_results:
                    st.write(f"Detected industry: {industry}")

    if st.button("Analyze Calls After Toxicity & Industry"):
        transcripts_texts = []
        transcript_files = [f for f in os.listdir(TRANSCRIPTS_DIR) if f.endswith("_transcript.txt")]
        if not transcript_files:
            st.warning("No transcript files found in the transcripts directory.")
        else:
            for filename in transcript_files:
                path = os.path.join(TRANSCRIPTS_DIR, filename)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        transcripts_texts.append(f.read())
                except Exception as e:
                    st.warning(f"Failed to read {filename}: {e}")

            if transcripts_texts:
                # Run combined toxicity, industry detection, and call analysis
                processed_results = bulk_process_calls_analysis(
                    transcripts_texts,
                    [industry for _, industry in bulk_detect_industry(transcripts_texts)]
                )
                for text, flagged, industry, analysis_path in processed_results:
                    st.markdown(f"**Toxicity flagged:** {flagged}")
                    st.markdown(f"**Detected industry:** {industry}")
                    if analysis_path.startswith("Analysis failed"):
                        st.error(analysis_path)
                    else:
                        st.markdown(f"### Call Analysis")
                        with open(analysis_path, "r", encoding="utf-8") as f:
                            st.markdown(f.read())

else:
    st.info("Please upload a file to get started.")
