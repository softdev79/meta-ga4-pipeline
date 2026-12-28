"""Where the answers come from: Amazon Bedrock, a model on your own computer (Ollama), or pretend models for practice without costs.

All of them take and give the same shape: the one of Bedrock's Converse API.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.request

from .exam import exam


class ModelDown(Exception):
    pass


def text_of(messages: list[dict]) -> str:
    return " ".join(block.get("text", "") for m in messages for block in m["content"])


def words(text: str) -> set[str]:
    return {w[:6] for w in re.findall(r"[a-z]{3,}", text.lower())} - {"the", "and", "for", "with", "how", "what", "can", "does"}


class Pretend:
    """Not a language model! It knows the answers of the exam, and gives a wrong one as often as its `skill` says.

    For every other question with a <policies> block it copies the best clause, so the copilot of Module 5 works with it too.
    """
    broken: set[str] = set()  # names of models that are "down", for practice

    def __init__(self, sleep=time.sleep) -> None:
        self.answers, self.sleep = {q["question"]: q for q in exam()}, sleep

    def converse(self, name: str, model: dict, body: dict) -> dict:
        if name in self.broken:
            raise ModelDown(f"{name} is down")
        question = text_of(body["messages"][-1:])
        luck = hashlib.blake2b(f"{name}|{question}".encode(), digest_size=4).digest()
        self.sleep(model["latency_ms"] / 1000 * (0.7 + luck[0] / 255 * 0.8))
        known = self.answers.get(question.strip())
        skill = model["skill"] - 20 * (name == os.environ.get("PRETEND_DRIFT"))  # "the provider changed the model behind the same name"
        if known:
            text = known["good_answer"] if int.from_bytes(luck[1:3]) % 100 < skill else known["bad_answer"]
        else:
            text = self.copy_a_clause(question)
        count = lambda s: max(1, round(len(s) / 4.2))  # a token is about four letters
        return {"output": {"message": {"role": "assistant", "content": [{"text": text}]}}, "stopReason": "end_turn",
                "usage": {"inputTokens": count(text_of(body["messages"]) + json.dumps(body.get("system", ""))), "outputTokens": count(text)}}

    @staticmethod
    def copy_a_clause(prompt: str) -> str:
        clauses = re.findall(r"^\[([^\]]+)\] (.+)$", prompt.partition("</policies>")[0], re.MULTILINE)
        if not clauses:
            return "I am only a pretend model. I know the exam questions and the clauses that you send me."
        asked = words(prompt.partition("</policies>")[2])
        source, clause = max(clauses, key=lambda c: len(asked & words(c[1])))
        return f"{clause} [{source}]." if asked & words(clause) else "NOT_COVERED"


class Bedrock:
    def __init__(self) -> None:
        self._client = None

    def converse(self, name: str, model: dict, body: dict) -> dict:
        import boto3
        from botocore.config import Config
        from botocore.exceptions import BotoCoreError, ClientError
        if self._client is None:  # one try only: the gateway itself decides what happens after a failure
            self._client = boto3.client("bedrock-runtime", config=Config(connect_timeout=3, read_timeout=30, retries={"total_max_attempts": 1}))
        try:
            answer = self._client.converse(modelId=model["id"], **{k: v for k, v in body.items() if k != "requestMetadata"})
        except (ClientError, BotoCoreError) as err:
            raise ModelDown(f"{name}: {err}") from None
        return {k: answer[k] for k in ("output", "stopReason", "usage")}


class Ollama:
    def converse(self, name: str, model: dict, body: dict) -> dict:
        limits = body.get("inferenceConfig", {})
        messages = [{"role": "system", "content": s["text"]} for s in body.get("system", [])]
        messages += [{"role": m["role"], "content": text_of([m])} for m in body["messages"]]
        ask = {"model": model["id"], "stream": False, "messages": messages, "options": {"num_predict": limits.get("maxTokens", 400), "temperature": limits.get("temperature", 0)}}
        url = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, json.dumps(ask).encode(), {"Content-Type": "application/json"}), timeout=120) as reply:
                answer = json.loads(reply.read())
        except OSError as err:
            raise ModelDown(f"{name}: {err}") from None
        return {"output": {"message": {"role": "assistant", "content": [{"text": answer["message"]["content"]}]}}, "stopReason": "end_turn",
                "usage": {"inputTokens": answer.get("prompt_eval_count", 0), "outputTokens": answer.get("eval_count", 0)}}


def embed(text: str, size: int = 512) -> list[float]:
    """Pretend embeddings: every piece of a word votes for a few of the 512 numbers. Texts with similar words get similar vectors."""
    vector = [0.0] * size
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        for piece in {word, *(f"_{word}_"[i:i + 3] for i in range(len(word)))}:
            n = int.from_bytes(hashlib.blake2b(piece.encode(), digest_size=4).digest())
            vector[n % size] += 1 if n >> 31 else -1
    length = sum(x * x for x in vector) ** 0.5 or 1
    return [x / length for x in vector]
