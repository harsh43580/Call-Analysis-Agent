"""
Industry Agent
--------------
Responsible for:
- Returning industry options and iconography
- Providing industry-specific configurations for transcription, guardrails, and analysis
"""

import enum
from typing import Dict, Any, List, Optional

# --- ENUM + Constants --- #

class Industry(enum.Enum):
    CUSTOMER_SERVICE = "Customer Service"
    SALES = "Sales & Marketing"
    HEALTHCARE = "Healthcare"
    LEGAL = "Legal & Compliance"
    EDUCATION = "Training & Education"
    MARKET_RESEARCH = "Market Research"
    FINANCIAL = "Financial Services"
    OTHER = "Other"

INDUSTRY_LIST: List[str] = [industry.value for industry in Industry]

INDUSTRY_ICONS: Dict[str, str] = {
    Industry.CUSTOMER_SERVICE.value:    "🏢",
    Industry.SALES.value:               "💼",
    Industry.HEALTHCARE.value:          "🏥",
    Industry.LEGAL.value:               "⚖️",
    Industry.EDUCATION.value:           "🎓",
    Industry.MARKET_RESEARCH.value:     "📞",
    Industry.FINANCIAL.value:           "🏦",
    Industry.OTHER.value:               "🔎"
}


# --- Public Interface --- #

def get_industry_options() -> List[str]:
    """Returns a list of supported industries (for UI dropdowns)."""
    return INDUSTRY_LIST

def get_industry_icon(industry: str) -> str:
    """Returns a friendly emoji icon for a given industry."""
    return INDUSTRY_ICONS.get(industry, "🔎")

def is_supported(industry: str) -> bool:
    """Returns True if the input is a valid industry."""
    return industry in INDUSTRY_LIST

def get_transcription_config(industry: str) -> Dict[str, Any]:
    """
    Returns transcription configuration tailored to the industry:
    - Special vocabulary
    - Domain context
    - Language model hints
    """
    base_config = {
        "provider": "whisper",
        "language": "en",
        "boost_vocab": [],
        "special_terms": None
    }

    match industry:
        case Industry.HEALTHCARE.value:
            base_config.update({
                "special_terms": "medical",
                "boost_vocab": ["patient", "diagnosis", "symptom"]
            })
        case Industry.LEGAL.value:
            base_config.update({
                "special_terms": "legal",
                "boost_vocab": ["statute", "evidence", "contract"]
            })
        case Industry.FINANCIAL.value:
            base_config.update({
                "special_terms": "financial",
                "boost_vocab": ["investment", "portfolio", "fraud"]
            })
        case Industry.SALES.value:
            base_config.update({
                "special_terms": "sales",
                "boost_vocab": ["lead", "pipeline", "proposal"]
            })

    return base_config


def get_guardrail_config(industry: str) -> Dict[str, Any]:
    """
    Returns guardrail config for redaction, moderation, or compliance.
    Customize per industry or fallback to default guardrail.
    """
    config_map = {
        Industry.HEALTHCARE.value: {
            "hf_model": "your-healthcare-compliance-model",
            "redact_pii": True,
            "compliance": "HIPAA"
        },
        Industry.LEGAL.value: {
            "hf_model": "your-legal-compliance-model",
            "redact_pii": True,
            "compliance": "Attorney-Client"
        },
        Industry.FINANCIAL.value: {
            "hf_model": "your-financial-guardrail-model",
            "redact_pii": True,
            "compliance": "PCI"
        }
    }

    return config_map.get(industry, {
        "hf_model": "meta-llama/Llama-Guard-3-8B",
        "redact_pii": True
    })


def get_analysis_config(industry: str) -> Dict[str, Any]:
    """
    Returns industry-specific analysis flags for post-transcription NLP or scoring.
    """
    analysis_map = {
        Industry.SALES.value: {
            "analysis_type": "lead_scoring",
            "track_objections": True
        },
        Industry.CUSTOMER_SERVICE.value: {
            "analysis_type": "sentiment_and_resolution",
            "track_satisfaction": True
        },
        Industry.HEALTHCARE.value: {
            "analysis_type": "symptom_detection",
            "track_medical_terms": True
        }
    }

    return analysis_map.get(industry, {})


def describe_industry(industry: str) -> str:
    """
    Returns a short industry description for UI or display purposes.
    """
    descriptions = {
        Industry.CUSTOMER_SERVICE.value: "Analyze quality, satisfaction, and compliance in support calls.",
        Industry.SALES.value: "Understand lead quality, objections, and conversion signals.",
        Industry.HEALTHCARE.value: "Extract symptoms, medical context, and ensure regulatory compliance.",
        Industry.LEGAL.value: "Detect legal terminology, risk, and compliance with privilege.",
        Industry.EDUCATION.value: "Evaluate training, engagement, and learning effectiveness.",
        Industry.MARKET_RESEARCH.value: "Spot market signals, sentiment, demographic insights.",
        Industry.FINANCIAL.value: "Ensure PCI and client compliance, detect financial risk.",
        Industry.OTHER.value: "Generic pipeline with moderate compliance guardrails."
    }
    return descriptions.get(industry, "No information available.")


# --- Demo Execution (Optional) --- #

if __name__ == "__main__":
    print("📊 Industry Agent Test")
    for industry in get_industry_options():
        print(f"{get_industry_icon(industry)} {industry}: {describe_industry(industry)}")
    
    selected = Industry.HEALTHCARE.value
    print("\n🛠 Sample Configuration for:", selected)
    print("Transcription:", get_transcription_config(selected))
    print("Guardrails:", get_guardrail_config(selected))
    print("Analytics:", get_analysis_config(selected))
