"""Turn a text into a list of numbers so that similar texts get similar lists."""
from __future__ import annotations

import json
import math
import urllib.request
import zlib
from collections import Counter

from .config import Settings, cost_usd
from .text import words

SIZE = 512


def _unit(vector: list[float]) -> list[float]:
    length = math.sqrt(sum(x * x for x in vector)) or 1.0
    return [x / length for x in vector]


class OfflineEmbedder:
    """No model at all: every word and every three-letter piece of a word gets a place in the list.

    It forgives spelling mistakes ("retrun" shares pieces with "return") but it does not know that a sneaker is a shoe.
    A trained model knows that. This one is free, instant, and always gives the same result, which is what tests need.
    """
    name = "offline-hash-512"
    understands = False  # it compares letters, not meaning

    def __init__(self) -> None:
        self.tokens = 0
        self.cost = 0.0

    def one(self, text: str) -> list[float]:
        vector = [0.0] * SIZE
        features: Counter[str] = Counter()
        for word in words(text):
            features[word] += 1
            padded = f"#{word}#"
            if len(word) > 3:
                for i in range(len(padded) - 2):
                    features["~" + padded[i:i + 3]] += 0.4
        for feature, count in features.items():
            place = zlib.crc32(feature.encode())
            vector[place % SIZE] += (1 if place & 0x8000_0000 else -1) * math.sqrt(count)
        return _unit(vector)

    def many(self, texts: list[str]) -> list[list[float]]:
        return [self.one(t) for t in texts]


class BedrockEmbedder:
    understands = True

    def __init__(self, settings: Settings, client=None) -> None:
        self.name = settings.embed_model
        self.tokens, self.cost = 0, 0.0
        if client is None:
            import boto3
            client = boto3.client("bedrock-runtime", region_name=settings.region)
        self.client = client

    def one(self, text: str) -> list[float]:
        body = json.dumps({"inputText": text, "dimensions": SIZE, "normalize": True})
        answer = json.loads(self.client.invoke_model(modelId=self.name, body=body)["body"].read())
        self.tokens += answer["inputTextTokenCount"]
        self.cost += cost_usd(self.name, answer["inputTextTokenCount"])
        return answer["embedding"]

    def many(self, texts: list[str]) -> list[list[float]]:
        return [self.one(t) for t in texts]  # this model takes one text per call


class OllamaEmbedder:
    understands = True

    def __init__(self, settings: Settings) -> None:
        self.name, self.url = settings.ollama_embed, settings.ollama_url
        self.tokens, self.cost = 0, 0.0

    def many(self, texts: list[str]) -> list[list[float]]:
        answer = post_json(f"{self.url}/api/embed", {"model": self.name, "input": texts})
        self.tokens += answer.get("prompt_eval_count", 0)
        return [_unit(v) for v in answer["embeddings"]]

    def one(self, text: str) -> list[float]:
        return self.many([text])[0]


def post_json(url: str, body: dict, timeout: float = 120) -> dict:
    request = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as answer:
        return json.load(answer)


def embedder_for(settings: Settings):
    return {"offline": OfflineEmbedder, "bedrock": lambda: BedrockEmbedder(settings), "ollama": lambda: OllamaEmbedder(settings)}[settings.brain]()
