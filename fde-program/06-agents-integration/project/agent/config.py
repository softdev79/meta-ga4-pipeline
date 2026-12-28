"""All settings in one place. Every value can be changed with an environment variable."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent


def env(name: str, default: str):
    return field(default_factory=lambda: os.environ.get(name, default))


@dataclass(frozen=True)
class Settings:
    brain: str = env("AGENT_BRAIN", "offline")  # offline | ollama | bedrock
    region: str = env("AWS_REGION", "us-east-1")
    chat_model: str = env("AGENT_CHAT_MODEL", "amazon.nova-lite-v1:0")
    ollama_url: str = env("OLLAMA_URL", "http://127.0.0.1:11434")
    ollama_model: str = env("OLLAMA_CHAT_MODEL", "llama3.2:3b")

    backend_url: str = env("MERIDIAN_URL", "http://127.0.0.1:8000")
    copilot_url: str = env("COPILOT_URL", "http://127.0.0.1:8100")
    partners_url: str = env("PARTNERS_URL", "http://127.0.0.1:8300")
    password: str = env("MERIDIAN_DEMO_PASSWORD", "meridian-demo")
    jwt_secret: str = env("MERIDIAN_JWT_SECRET", "dev-only-jwt-secret-that-everyone-can-read")
    shipping_key: str = env("SWIFTSHIP_KEY", "demo-shipping-key")
    crm_client: str = env("DESKPOINT_CLIENT", "meridian-agent")
    crm_secret: str = env("DESKPOINT_SECRET", "demo-crm-secret")

    data_file: Path = field(default_factory=lambda: Path(os.environ.get("AGENT_DATA", PROJECT / "build" / "agent.db")))
    table: str = env("AGENT_TABLE", "")  # set on AWS: approvals and audit in DynamoDB instead of the file above
    threads_table: str = env("AGENT_THREADS_TABLE", "")
    topic: str = env("APPROVAL_TOPIC", "")  # set on AWS: an SNS topic that tells people about new requests

    max_steps: int = 8  # an agent that needs more than 8 steps is lost, and every step costs money
    expire_hours: int = 48
    messages_per_minute: int = 20
