Call Analysis Agent
A comprehensive AI-powered pipeline for automated analysis of customer call recordings. This project transcribes, analyzes, and extracts actionable insights from voice recordings, integrating speech transcription, toxicity detection, industry classification, and detailed call analysis using advanced generative AI.

Features
Audio Processing Pipeline: Download, validate, enhance, and transcribe customer call audio files.

Toxicity Detection: Analyze transcripts for toxic content using guardrails to flag risky conversations.

Industry Detection: Automatically classify the industry context of calls through natural language understanding.

Advanced Call Analysis: Leverage Google Gemini generative AI to produce structured markdown reports with call summaries, intent, tone, key actions, and improvement suggestions.

Batch Processing & Integration: Supports bulk operations on audio files and transcripts with consistent and modular functions.

Streamlit User Interface: Interactive web app for uploading call data, selecting recordings, performing bulk operations, and viewing transcripts and analyses.

Extensible Modular Design: Clear separation of concerns, enabling integration with other services and customization.

Project Structure
services/audio_processor.py
Core audio and transcript processing functions including downloading, enhancing, transcription, toxicity and industry checks, saving/loading transcripts, and integrating call analysis.

analyzer.py
Implements the Gemini AI call analysis function that generates detailed structured analyses from transcripts.

main.py
Streamlit application providing user interaction for uploading audio metadata files, selecting recordings, and executing the processing pipeline with visual feedback.

downloads/
Default folders used for storing raw audio (raw), enhanced audio (enhanced), transcripts (transcripts), and analysis reports (analysis).

Setup Instructions
Clone the repository

text
git clone https://github.com/harsh43580/Call-Analysis-Agent.git
cd Call-Analysis-Agent
Install Python dependencies
Use a virtual environment to isolate dependencies:

text
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

pip install -r requirements.txt
Configure environment variables
Create a .env file with your Google Gemini API key:

text
GEMINI_API_KEY=your_gemini_api_key_here
Run the Streamlit app

text
streamlit run main.py
Usage Guide
Upload Metadata File
Upload an Excel, CSV, or JSON file containing audio URLs or paths.

Select Audio Column
Choose the column containing audio source links in your dataset.

Select Specific Recordings
Use checkboxes to pick recordings for analysis.

Bulk Operations

Download raw audio files.

Validate calls for quality.

Enhance audio for better transcription quality.

Transcribe audio files into text.

Check toxicity in transcripts.

Detect the industry from transcripts.

Analyze calls using generative AI to get actionable reports.

View Results
Transcriptions, toxicity flags, industry tags, and detailed analysis reports are shown directly in the app.

Key Components Overview
Audio Processing (audio_processor.py)
Modular functions for each step:

bulk_download_audio, bulk_validate_calls, bulk_enhance_audio, bulk_transcribe_audio

bulk_check_toxicity, bulk_detect_industry, bulk_save_transcripts

Helper for consistent transcript filename handling.

Integration with Gemini call analysis through analyze_calls_on_transcripts.

Gemini AI Call Analysis (analyzer.py)
Sends transcript and optional industry info as prompt.

Returns a structured analysis with summary, intent, tone, action items, and suggestions.

Saves analysis as markdown with timestamped filenames.

Streamlit UI (main.py)
Easy-to-use web interface.

Stepwise interaction and feedback.

Integrates all bulk functions and displays outputs clearly.

Troubleshooting & Notes
Ensure consistent naming conventions for transcript files across saving and loading to avoid "No transcript found" errors. Use centralized filename logic.

Gemini API usage expects the prompt to be passed as a plain list of strings to avoid schema validation errors.

Transcripts must be saved in downloads/transcripts folder with _transcript.txt suffix.

Analysis reports are saved in downloads/analysis.

Quality of output depends on audio clarity, transcription accuracy, and contextual info passed to Gemini.

Contributions
Contributions are welcome! Please fork the repo and submit pull requests to improve functionality, add features, or fix bugs.

License
Specify your license here (e.g., MIT).

This AI-driven call analysis agent empowers organizations to effortlessly extract deep insights and improve customer interactions through automation and generative AI.