import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    github_gist_api: str
    timeout: float
    per_page: int

def get_settings() -> Settings:
    return Settings(
        github_gist_api=os.environ["GITHUB_GIST_API"],
        timeout=float(os.environ["timeout"]),
        per_page=int(os.environ["per_page"])
    )