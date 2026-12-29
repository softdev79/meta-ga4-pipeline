"""Settings from environment variables. Nothing here needs a cloud account: the default brain runs offline."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


def _env(name: str, default: str):
    return field(default_factory=lambda: os.environ.get(name, default))


@dataclass(frozen=True)
class Settings:
    brain: str = _env("COPILOT_BRAIN", "offline")  # offline | ollama | bedrock
    policies: Path = field(default_factory=lambda: Path(os.environ.get("COPILOT_POLICIES", PROJECT / "policies")))
    index_file: Path = field(default_factory=lambda: Path(os.environ.get("COPILOT_INDEX", PROJECT / "build" / "index.json")))
    traces_file: Path = field(default_factory=lambda: Path(os.environ.get("COPILOT_TRACES", PROJECT / "build" / "traces.db")))
    jwt_secret: str = _env("MERIDIAN_JWT_SECRET", "dev-only-jwt-secret-that-everyone-can-read")  # the same one as in Module 3
    region: str = _env("AWS_REGION", "us-east-1")
    chat_model: str = _env("COPILOT_CHAT_MODEL", "amazon.nova-micro-v1:0")
    embed_model: str = _env("COPILOT_EMBED_MODEL", "amazon.titan-embed-text-v2:0")
    vector_index: str = _env("COPILOT_VECTOR_INDEX", "")  # the ARN of an S3 Vectors index; empty means: use the local file
    ollama_url: str = _env("OLLAMA_URL", "http://127.0.0.1:11434")
    ollama_chat: str = _env("OLLAMA_CHAT_MODEL", "llama3.2:3b")
    ollama_embed: str = _env("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    search: str = "hybrid"  # hybrid | keyword | vector
    top_k: int = 4  # how many clauses the writer gets to see
    min_evidence: float = field(default_factory=lambda: float(os.environ.get("COPILOT_MIN_EVIDENCE", "0")))  # 0 means: the default of the brain
    questions_per_minute: int = 30

    @property
    def evidence_needed(self) -> float:
        """Below this we say "I do not know". The offline value was found with `python -m copilot tune`.

        A real model reads the clauses and can say NOT_COVERED itself, so there the limit only stops hopeless questions.
        """
        return self.min_evidence or (0.50 if self.brain == "offline" else 0.20)


# US dollars for one million tokens (in, out), us-east-1. Check the Bedrock price page before you trust these numbers.
PRICES = {
    "amazon.nova-micro-v1:0": (0.035, 0.14),
    "amazon.nova-lite-v1:0": (0.06, 0.24),
    "amazon.titan-embed-text-v2:0": (0.02, 0.0),
}


def cost_usd(model: str, tokens_in: int, tokens_out: int = 0) -> float:
    price_in, price_out = PRICES.get(model, (0.0, 0.0))
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000
