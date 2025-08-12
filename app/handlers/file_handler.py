import os
import pandas as pd
from typing import Tuple
from agents.file_agent import FileAgent
import shutil

# Import your filename helper from downloader module
from handlers.downloader import create_meaningful_filename

file_agent = FileAgent()


def load_uploaded_file(uploaded_file, save_dir="downloads/raw") -> Tuple[pd.DataFrame, str]:
    """
    Save uploaded file and return DataFrame + file path.
    """
    os.makedirs(save_dir, exist_ok=True)
    file_path = os.path.join(save_dir, uploaded_file.name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    ext = uploaded_file.name.split(".")[-1]
    if ext == "json":
        df = pd.read_json(file_path)
    elif ext in ["xlsx", "xls"]:
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format")

    return df, file_path


def save_audio_file_locally(file_data: bytes, row, idx: int, save_dir: str = "downloads/raw") -> str:
    """
    Save raw audio bytes to disk with a meaningful filename generated from row and idx.
    """
    os.makedirs(save_dir, exist_ok=True)
    filename = create_meaningful_filename(row, idx)
    file_path = os.path.join(save_dir, filename)

    with open(file_path, "wb") as f:
        f.write(file_data)

    return file_path


def get_recordings_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, str]:
    """
    Detect audio columns using FileAgent and return rows with non-null audio paths and selected audio column name.
    """
    audio_columns = file_agent.detect_audio_columns(df)
    if not audio_columns:
        raise ValueError("No audio columns detected in the uploaded file.")

    audio_col = audio_columns[0]  # Take the first detected audio column
    return df[df[audio_col].notnull()], audio_col


def save_raw_audio(source_path: str, row=None, idx=None, save_dir: str = "downloads/raw") -> str:
    """
    Copy the existing audio file at source_path into downloads/raw with a meaningful filename.
    If row and idx are provided, use them to generate the filename; otherwise, keep original filename.
    """
    os.makedirs(save_dir, exist_ok=True)

    if row is not None and idx is not None:
        filename = create_meaningful_filename(row, idx)
    else:
        filename = os.path.basename(source_path)

    dest_path = os.path.join(save_dir, filename)
    shutil.copy(source_path, dest_path)  # Copy original file to raw directory with new name

    return dest_path
