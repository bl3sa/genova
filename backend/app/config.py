import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    ai_api_key: str = ""
    ai_api_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4.1-mini"
    ncbi_api_key: str = ""

    @classmethod
    def from_environment(cls) -> "Settings":
        load_dotenv(Path(__file__).resolve().parents[2] / ".env")
        return cls(
            ai_api_key=os.getenv("AI_API_KEY", "").strip(),
            ai_api_base_url=os.getenv("AI_API_BASE_URL", "").strip() or cls.ai_api_base_url,
            ai_model=os.getenv("AI_MODEL", "").strip() or cls.ai_model,
            ncbi_api_key=os.getenv("NCBI_API_KEY", "").strip(),
        )
