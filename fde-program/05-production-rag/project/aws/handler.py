"""AWS Lambda entry point. Two very different callers end up here: S3 ("a policy file changed") and the web ("a question")."""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path

import boto3
import jwt

from copilot.auth import read_token
from copilot.config import Settings
from copilot.documents import by_clause, load
from copilot.embed import embedder_for
from copilot.managed import S3VectorsIndex
from copilot.pipeline import create
from copilot.traces import LogTraces

FOLDER = Path("/tmp/policies")
os.environ["COPILOT_POLICIES"] = str(FOLDER)
if name := os.environ.get("GATEWAY_KEY_PARAMETER"):  # Module 8: boto3 sends this key to the gateway instead of signing for Bedrock
    os.environ["AWS_BEARER_TOKEN_BEDROCK"] = boto3.client("ssm").get_parameter(Name=name, WithDecryption=True)["Parameter"]["Value"]
_copilot = None  # kept between calls while this copy of the function stays warm
_secret = None


def fetch_policies() -> None:
    FOLDER.mkdir(exist_ok=True)
    for old in FOLDER.iterdir():
        old.unlink()
    bucket = boto3.resource("s3").Bucket(os.environ["POLICY_BUCKET"])
    for item in bucket.objects.all():
        bucket.download_file(item.key, str(FOLDER / Path(item.key).name))


def refresh() -> dict:
    """A policy changed: read all of them again. A broken file raises an error, the alarm rings, and the old index stays in use."""
    fetch_policies()
    settings = Settings()
    chunks = [chunk for document in load(FOLDER) for chunk in by_clause(document)]
    written, deleted = S3VectorsIndex.open(settings, embedder_for(settings)).replace(chunks)
    print(json.dumps({"kind": "refresh", "written": written, "deleted": deleted}))
    return {"written": written, "deleted": deleted}


def answer(status: int, body: dict) -> dict:
    return {"statusCode": status, "headers": {"Content-Type": "application/json"}, "body": json.dumps(body)}


def web(event: dict) -> dict:
    global _copilot, _secret
    path = event["rawPath"]
    if _copilot is None or path == "/copilot/health":  # health also picks up a new index version
        fetch_policies()  # for the glossary
        _copilot = create(Settings(), LogTraces())
    if path == "/copilot/health":
        return answer(200, {"status": "ok", "brain": _copilot.writer.name, "clauses": len(_copilot.index.chunks), "index_version": _copilot.index.version})
    if _secret is None:
        _secret = boto3.client("ssm").get_parameter(Name=os.environ["JWT_PARAMETER"], WithDecryption=True)["Parameter"]["Value"]
    try:
        me = read_token(event["headers"].get("authorization", "").removeprefix("Bearer "), _secret)
    except jwt.InvalidTokenError:
        return answer(401, {"detail": "Please log in again."})
    try:
        raw = event.get("body") or "{}"
        body = json.loads(base64.b64decode(raw) if event.get("isBase64Encoded") else raw)
        if path == "/copilot/ask":
            reply = _copilot.ask(str(body["question"]), me["sub"], me["role"])
            return answer(200, {"answer": reply.answer, "outcome": reply.outcome, "citations": reply.citations, "trace_id": reply.trace_id})
        if path == "/copilot/feedback":
            _copilot.traces.rate(str(body["trace_id"]), me["sub"], bool(body["helpful"]))
            return answer(200, {"thanks": True})
    except (KeyError, ValueError):
        return answer(422, {"detail": "The request is not complete."})
    return answer(404, {"detail": "Unknown path."})


def handler(event: dict, context) -> dict:
    return refresh() if "Records" in event else web(event)
