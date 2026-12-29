"""The cloud and Ollama versions, tested without either: stand-ins that speak the same language as the real services."""
import io
import json
import threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer

import boto3
import jwt
import pytest
from botocore.stub import ANY, Stubber

from copilot.embed import BedrockEmbedder, OfflineEmbedder, OllamaEmbedder
from copilot.generate import PROMPT_VERSION, BedrockWriter, OllamaWriter
from copilot.managed import S3VectorsIndex

moto = pytest.importorskip("moto")
ARN = "arn:aws:s3vectors:us-east-1:123456789012:bucket/policies/index/clauses"


@pytest.fixture(autouse=True)
def fake_login(monkeypatch):
    for name in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        monkeypatch.setenv(name, "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.delenv("AWS_ENDPOINT_URL", raising=False)


def converse_answer(text):
    return {"output": {"message": {"role": "assistant", "content": [{"text": text}]}}, "stopReason": "end_turn",
            "usage": {"inputTokens": 800, "outputTokens": 25, "totalTokens": 825}, "metrics": {"latencyMs": 400}}


def test_bedrock_writer(copilot, settings):
    client = boto3.client("bedrock-runtime")
    hits = copilot.find("How long can shoes be returned?", "support")
    with Stubber(client) as stub:
        stub.add_response("converse", converse_answer("Within 30 days after delivery [returns 1.1]."),
                          {"modelId": "amazon.nova-micro-v1:0", "system": ANY, "messages": ANY, "inferenceConfig": {"maxTokens": 400, "temperature": 0}, "requestMetadata": {"prompt": PROMPT_VERSION}})
        draft = BedrockWriter(settings, client).write("How long can shoes be returned?", hits)
    assert draft.text == "Within 30 days after delivery." and draft.sources == ["returns 1.1"]
    assert draft.cost == pytest.approx((800 * 0.035 + 25 * 0.14) / 1e6)


def test_bedrock_embedder(settings):
    client = boto3.client("bedrock-runtime")
    with Stubber(client) as stub:
        body = json.dumps({"embedding": [1.0] + [0.0] * 511, "inputTextTokenCount": 7}).encode()
        stub.add_response("invoke_model", {"body": io.BytesIO(body), "contentType": "application/json"}, {"modelId": "amazon.titan-embed-text-v2:0", "body": ANY})
        embedder = BedrockEmbedder(settings, client)
        assert len(embedder.one("shoes")) == 512 and embedder.tokens == 7


def test_ollama(copilot, settings):
    class Server(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            answer = ({"embeddings": [[3.0, 4.0]] * len(body["input"]), "prompt_eval_count": 5} if self.path == "/api/embed" else
                      {"message": {"role": "assistant", "content": "30 days [returns 1.1]."}, "prompt_eval_count": 700, "eval_count": 9})
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(answer).encode())

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        local = replace(settings, ollama_url=f"http://127.0.0.1:{server.server_port}")
        assert OllamaEmbedder(local).one("shoes") == [0.6, 0.8]
        draft = OllamaWriter(local).write("shoes?", copilot.find("How long can shoes be returned?", "support"))
        assert (draft.text, draft.sources, draft.tokens_out) == ("30 days.", ["returns 1.1"], 9)
    finally:
        server.shutdown()


def test_managed_search_asks_for_both_and_filters_by_role(copilot):
    client = boto3.client("s3vectors")
    chunk = copilot.index.chunks[0]
    metadata = {"doc": chunk.doc, "title": chunk.title, "label": chunk.label, "heading": chunk.heading, "clause": chunk.text,
                "audience": list(chunk.audience), "covers": list(chunk.covers), "searchable": chunk.searchable}
    with Stubber(client) as stub:
        stub.add_response("query_vectors", {"distanceMetric": "cosine", "vectors": [
            {"key": chunk.id, "metadata": metadata, "scores": {"fused": 0.03, "vectorDistance": 0.4}}]},
            {"indexArn": ARN, "topK": 4, "filter": {"audience": {"$eq": "ops"}}, "returnMetadata": True, "returnDistance": True, "returnScores": True,
             "queryVector": ANY, "queryTexts": [{"metadataKey": "searchable", "text": "cancel"}]})
        hits = S3VectorsIndex(ARN, OfflineEmbedder(), client, copilot.index.chunks).search("cancel", "ops")
    assert hits[0].chunk == chunk and hits[0].evidence == 0.6


@moto.mock_aws
def test_lambda_refreshes_and_answers(monkeypatch, settings, token, tmp_path):
    from copilot.config import PROJECT
    s3, vectors = boto3.client("s3"), boto3.client("s3vectors")
    s3.create_bucket(Bucket="policy-files")
    for file in (PROJECT / "policies").iterdir():
        s3.upload_file(str(file), "policy-files", file.name)
    vectors.create_vector_bucket(vectorBucketName="policies")
    vectors.create_index(vectorBucketName="policies", indexName="clauses", dataType="float32", dimension=512, distanceMetric="cosine")
    arn = vectors.get_index(vectorBucketName="policies", indexName="clauses")["index"]["indexArn"]
    boto3.client("ssm").put_parameter(Name="/meridian/jwt-secret", Value=settings.jwt_secret, Type="SecureString")
    for name, value in {"POLICY_BUCKET": "policy-files", "COPILOT_VECTOR_INDEX": arn, "JWT_PARAMETER": "/meridian/jwt-secret", "COPILOT_BRAIN": "offline"}.items():
        monkeypatch.setenv(name, value)
    import handler
    monkeypatch.setattr(handler, "FOLDER", tmp_path / "policies")
    monkeypatch.setenv("COPILOT_POLICIES", str(tmp_path / "policies"))

    assert handler.handler({"Records": [{}]}, None) == {"written": 80, "deleted": 0}
    s3.delete_object(Bucket="policy-files", Key="warranty.md")
    assert handler.handler({"Records": [{}]}, None) == {"written": 72, "deleted": 8}

    call = lambda path, body=None, auth="": handler.handler({"rawPath": path, "headers": {"authorization": auth}, "body": json.dumps(body or {})}, None)  # noqa: E731
    assert json.loads(call("/copilot/health")["body"])["clauses"] == 72
    assert call("/copilot/ask", {"question": "hi"})["statusCode"] == 401
    # the mock cannot search vectors, so the local search stands in for that one call
    from copilot.evals import fresh
    monkeypatch.setattr(handler._copilot, "index", fresh(settings).index)
    answer = call("/copilot/ask", {"question": "How long is a gift card valid?"}, f"Bearer {token()}")
    assert "12 months" in json.loads(answer["body"])["answer"]
    assert call("/copilot/ask", {}, f"Bearer {token()}")["statusCode"] == 422
    with pytest.raises(jwt.InvalidTokenError):
        handler.read_token("rubbish", settings.jwt_secret)
