import pandas as pd

class FileAgent:
    def detect_audio_columns(self, df: pd.DataFrame) -> list:
        """Detect columns likely containing audio file paths (based on file extensions)."""
        audio_extensions = [".mp3", ".wav", ".m4a", ".flac"]

        audio_columns = []
        for column in df.columns:
            sample_values = df[column].dropna().astype(str).head(10)
            if any(any(ext in val.lower() for ext in audio_extensions) for val in sample_values):
                audio_columns.append(column)

        return audio_columns
