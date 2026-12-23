"""Provider abstraction. EchoProvider runs locally; HttpProvider talks to
any OpenAI-compatible chat endpoint when LLM_API_KEY / LLM_BASE_URL are set."""
import os
from typing import Protocol
import httpx

class Provider(Protocol):
    name: str
    def complete(self, prompt: str, model: str) -> str: ...

class EchoProvider:
    """Deterministic local provider for development and tests."""
    name = "echo"
    def complete(self, prompt: str, model: str) -> str:
        return f"[echo:{model}] {prompt}"

class HttpProvider:
    name = "http"
    def __init__(self, base_url: str | None = None, api_key: str | None = None,
                 timeout: float = 30.0) -> None:
        self.base_url = (base_url or os.environ.get("LLM_BASE_URL", "")).rstrip("/")
        self.api_key = api_key or os.environ.get("LLM_API_KEY", "")
        self.timeout = timeout
        if not self.base_url or not self.api_key:
            raise ValueError("LLM_BASE_URL and LLM_API_KEY are required for HttpProvider")

    def complete(self, prompt: str, model: str) -> str:
        resp = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": model, "messages": [{"role": "user", "content": prompt}]},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

def default_provider() -> Provider:
    if os.environ.get("LLM_API_KEY") and os.environ.get("LLM_BASE_URL"):
        return HttpProvider()
    return EchoProvider()
