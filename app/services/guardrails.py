import os
import requests
import logging
from dotenv import load_dotenv

# Set up logging
logger = logging.getLogger("guardrails")
logging.basicConfig(level=logging.INFO)

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")
if not HF_API_KEY:
    raise EnvironmentError("❌ HF_API_KEY not found in environment variables.")

API_URL = "https://api-inference.huggingface.co/models/unitary/toxic-bert"
HEADERS = {"Authorization": f"Bearer {HF_API_KEY}"}


def check_toxicity(text: str, threshold: float = 0.7) -> bool:
    """
    Check if input text is toxic using HuggingFace's unitary/toxic-bert model.
    Returns True if any toxicity-related score exceeds the threshold.
    """
    try:
        response = requests.post(API_URL, headers=HEADERS, json={"inputs": text}, timeout=10)
        response.raise_for_status()
        results = response.json()

        # Check each label score
        for result in results[0]:
            label = result.get("label", "").lower()
            score = result.get("score", 0)
            logger.info(f"{label}: {score:.4f}")
            if "tox" in label and score >= threshold:
                return True  # Toxic content detected

        return False  # Safe content

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error while checking toxicity: {e}")
    except (TypeError, KeyError, IndexError) as e:
        logger.error(f"Invalid response format from toxicity model: {e}")
    except Exception as e:
        logger.error(f"Unexpected error during toxicity check: {e}")
    
    return False  # Fail-safe: treat as non-toxic if check fails


