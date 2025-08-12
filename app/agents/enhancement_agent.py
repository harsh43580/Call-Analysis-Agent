import os
import numpy as np
import noisereduce as nr
from pydub import AudioSegment
from scipy.io import wavfile
import logging
import tempfile


# Setup logger
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def enhance_audio(input_path: str, output_dir: str, enhanced_suffix: str = "_enhanced") -> str:
    """
    Enhances audio quality by:
    - Converting to mono channel, 16kHz WAV format
    - Normalizing volume to a standard dBFS
    - Reducing background noise using spectral gating
    - Saving the enhanced audio to output_dir with enhanced_suffix in filename

    Args:
        input_path (str): Path to input audio file.
        output_dir (str): Directory to save enhanced audio.
        enhanced_suffix (str): Suffix to append to filename before extension.

    Returns:
        str: Path to enhanced audio file.
    """
    try:
        os.makedirs(output_dir, exist_ok=True)

        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_filename = f"{base_name}{enhanced_suffix}.wav"
        output_path = os.path.join(output_dir, output_filename)

        # Load and resample audio
        audio = AudioSegment.from_file(input_path)
        audio = audio.set_channels(1).set_frame_rate(16000)

        # Normalize volume
        target_dBFS = -20.0
        change_in_dBFS = target_dBFS - audio.dBFS
        audio = audio.apply_gain(change_in_dBFS)

        # Export to temp WAV file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            audio.export(temp_file.name, format="wav")
            temp_path = temp_file.name

        # Read audio data and reduce noise
        rate, data = wavfile.read(temp_path)
        if data.ndim > 1:
            data = data.mean(axis=1)

        reduced_noise = nr.reduce_noise(y=data, sr=rate)

        # Write enhanced output
        wavfile.write(output_path, rate, reduced_noise.astype(np.int16))

        # Cleanup temp file
        os.remove(temp_path)

        logger.info(f"✅ Audio enhanced and saved to: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"❌ Audio enhancement failed for {input_path}: {e}")
        raise RuntimeError(f"Audio enhancement failed: {e}")
