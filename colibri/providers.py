"""Replaceable inference providers. Provider output never owns identity or memory."""
from typing import Protocol
import httpx


class ModelProvider(Protocol):
    async def complete(self, messages: list[dict[str, str]]) -> str: ...


class MockProvider:
    async def complete(self, messages: list[dict[str, str]]) -> str:
        user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        return f"[mock provider] Colibrì received: {user}"


class OpenAICompatibleProvider:
    def __init__(self, base_url: str, model: str, api_key: str = "", timeout: float = 45):
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    async def complete(self, messages: list[dict[str, str]]) -> str:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                self.url, headers=headers,
                json={"model": self.model, "messages": messages, "stream": False},
            )
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"]


def build_provider(settings) -> ModelProvider:
    if settings.provider == "mock":
        return MockProvider()
    if settings.provider in {"openai_compatible", "local"}:
        return OpenAICompatibleProvider(
            settings.base_url, settings.model, settings.api_key, settings.request_timeout
        )
    raise ValueError(f"Unsupported provider: {settings.provider}")
