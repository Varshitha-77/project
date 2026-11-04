"""
config.py — Configuration loader for Library AI Agent.
Reads IBM Cloud / watsonx.ai credentials from environment variables.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # IBM watsonx.ai credentials
    WATSONX_API_KEY: str = os.getenv("WATSONX_API_KEY", "")
    WATSONX_PROJECT_ID: str = os.getenv("WATSONX_PROJECT_ID", "")
    WATSONX_URL: str = os.getenv(
        "WATSONX_URL", "https://us-south.ml.cloud.ibm.com"
    )

    # IBM Granite model ID (Lite-tier available model)
    GRANITE_MODEL_ID: str = os.getenv(
        "GRANITE_MODEL_ID", "ibm/granite-4-h-small"
    )

    # Generation parameters
    MAX_NEW_TOKENS: int = int(os.getenv("MAX_NEW_TOKENS", "512"))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    TOP_P: float = float(os.getenv("TOP_P", "0.9"))
    REPETITION_PENALTY: float = float(os.getenv("REPETITION_PENALTY", "1.1"))

    # Application settings
    APP_NAME: str = "Library AI Agent"
    MAX_RECOMMENDATIONS: int = int(os.getenv("MAX_RECOMMENDATIONS", "5"))
    WAITLIST_LIMIT: int = int(os.getenv("WAITLIST_LIMIT", "10"))

    @classmethod
    def validate(cls) -> bool:
        """Return True if mandatory IBM Cloud credentials are set."""
        missing = []
        if not cls.WATSONX_API_KEY:
            missing.append("WATSONX_API_KEY")
        if not cls.WATSONX_PROJECT_ID:
            missing.append("WATSONX_PROJECT_ID")
        if missing:
            print(
                f"[Config] WARNING: Missing env vars: {', '.join(missing)}\n"
                f"         IBM Granite responses will be simulated (demo mode)."
            )
            return False
        return True
