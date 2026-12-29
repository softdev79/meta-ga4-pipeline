"""Optional: let a language model choose the words. The rules (engine.py) have already decided what is said.

    --brain offline    the text of the scenario, word for word (free, no internet)
    --brain ollama     a model on your own computer (free). OLLAMA_URL, OLLAMA_CHAT_MODEL
    --brain bedrock    Amazon Bedrock, a fraction of a cent per game. AWS_REGION, LAB_CHAT_MODEL
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request

RULES = """You play {name}, {role} at {client}. Mood: {mood}.
A consultant asked you something. Answer with the CONTENT below in your own words: spoken language, first person, at most four short sentences.
Do not add facts, numbers, names or promises that are not in the content. Do not leave out a number. No lists, no headings."""


def offline(person: dict, client: str, question: str, content: str) -> str:
    return content


def careful(speak):
    """If the model loses a number or invents one, we take the original text. A wrong number in an interview costs a week later."""
    def say(person: dict, client: str, question: str, content: str) -> str:
        try:
            said = speak(RULES.format(client=client, **{k: person.get(k, "friendly, in a hurry") for k in ("name", "role", "mood")}), f"QUESTION: {question}\nCONTENT: {content}").strip()
        except Exception as e:  # noqa: BLE001  # the game goes on without the model
            print(f"(the model did not answer: {e})", file=sys.stderr)
            return content
        numbers = lambda text: sorted(set(re.findall(r"\d[\d,.]*\d|\d", text)))
        return said if said and numbers(said) == numbers(content) else content
    return say


def ollama(system: str, text: str) -> str:
    body = {"model": os.environ.get("OLLAMA_CHAT_MODEL", "llama3.2:3b"), "stream": False, "options": {"temperature": 0.6}, "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]}
    request = urllib.request.Request(os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as r:
        return json.load(r)["message"]["content"]


def bedrock(system: str, text: str) -> str:
    import boto3
    client = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "us-east-1"))
    answer = client.converse(modelId=os.environ.get("LAB_CHAT_MODEL", "amazon.nova-micro-v1:0"), system=[{"text": system}], messages=[{"role": "user", "content": [{"text": text}]}], inferenceConfig={"maxTokens": 250, "temperature": 0.6})
    return answer["output"]["message"]["content"][0]["text"]


BRAINS = {"offline": offline, "ollama": careful(ollama), "bedrock": careful(bedrock)}
