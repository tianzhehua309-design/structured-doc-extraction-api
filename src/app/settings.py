import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    llm_base_url: str | None
    llm_api_key:str | None
    llm_model:str
    llm_timeout:float
    llm_max_retries:int
    llm_backoff_seconds:float

def get_settings() -> Settings:
    return Settings(
        llm_base_url=os.getenv("LLM_BASE_URL","https://api.openai.com/v1").strip(),
        llm_api_key=os.getenv("LLM_API_KEY","").strip() or None ,
        llm_model=os.getenv("LLM_MODEL","gpt-4.1-mini").strip(),
        llm_timeout=float(os.getenv("LLM_TIMEOUT","30.0")),
        llm_max_retries=int(os.getenv("LLM_MAX_RETRIES","2")),
        llm_backoff_seconds=float(os.getenv("LLM_BACKOFFSE","0.2")),
    )