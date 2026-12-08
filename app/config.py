import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    github_gist_api: str
    timeout: float
    per_page: int

def get_settings() -> Settings:
    return Settings(
        # github_gist_api=os.environ["GITHUB_GIST_API"],
        # timeout=float(os.environ["timeout"]),
        # per_page=int(os.environ["per_page"])
        github_gist_api=os.environ.get("GITHUB_GIST_API","https://api.github.com"),
        timeout=float(os.environ.get("timeout",10)),
        per_page=int(os.environ.get("per_page",100))
    )