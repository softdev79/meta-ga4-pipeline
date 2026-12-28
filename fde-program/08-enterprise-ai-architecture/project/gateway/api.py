# The gateway as a web service on port 8400. It speaks the same language as Amazon Bedrock, so every program that can use Bedrock
# can use the gateway: only the address changes (AWS_ENDPOINT_URL_BEDROCK_RUNTIME), and the "model id" is the name of your feature.
import hmac
import json
import os
import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from .core import Gateway, Refused
from .providers import embed


def create_app(gateway: Gateway, keys: dict[str, str] | None = None) -> FastAPI:
    """keys: feature -> its secret key. Without keys everybody may call, so then we listen only on 127.0.0.1."""
    app = FastAPI(title="Meridian AI gateway", openapi_url=None if keys else "/openapi.json")

    def caller(request: Request) -> str | None:
        if not keys:
            return None
        sent = request.headers.get("authorization", "").removeprefix("Bearer ")
        for feature, key in keys.items():
            if hmac.compare_digest(sent.encode(), key.encode()):
                return feature
        raise Refused(403, "AccessDeniedException", "Unknown key.")

    async def raw(request: Request) -> bytes:
        return await request.body()

    def local_only() -> None:
        if keys:  # on the internet these pages would tell everybody which models we use and what we pay
            raise Refused(404, "ResourceNotFoundException", "Unknown path.")

    @app.exception_handler(Refused)
    def refused(request, err: Refused):
        return JSONResponse({"message": err.message}, err.status, {"x-amzn-ErrorType": err.kind})  # boto3 turns this into the right exception

    @app.post("/model/{feature}/converse")
    def converse(feature: str, body: dict, response: Response, who: str | None = Depends(caller)):
        if who and who != feature:  # otherwise the agent could spend the budget of the copilot
            raise Refused(403, "AccessDeniedException", f"The key of {who} is not valid for {feature}.")
        answer, facts = gateway.converse(feature, body)
        response.headers["x-gateway-model"], response.headers["x-gateway-cached"] = facts["model"], str(facts["cached"]).lower()
        response.headers["x-gateway-trace"] = facts["trace_id"]
        return answer

    @app.post("/model/{model}/invoke")
    def invoke(model: str, body: bytes = Depends(raw), who: str | None = Depends(caller)):
        """Embeddings for the search of Module 5. GATEWAY_EMBEDDINGS=bedrock passes them on to the real model."""
        if os.environ.get("GATEWAY_EMBEDDINGS") == "bedrock":
            import boto3
            return Response(boto3.client("bedrock-runtime").invoke_model(modelId=model, body=body)["body"].read(), media_type="application/json")
        text = json.loads(body)["inputText"]
        return {"embedding": embed(text), "inputTextTokenCount": max(1, len(text) // 4)}

    @app.get("/healthz")
    def health():
        return {"status": "ok", "features": len(gateway.registry.features)}

    @app.get("/metrics", dependencies=[Depends(local_only)])
    def metrics():
        return Response(generate_latest(gateway.numbers), media_type=CONTENT_TYPE_LATEST)

    @app.get("/fleet", dependencies=[Depends(local_only)])
    def fleet():
        features = {name: {**f, "spent_today": gateway.store.spent(name)} for name, f in gateway.registry.features.items()}
        return {"features": features, "usage": gateway.store.rows(),
                "models": {name: {**m, "exam": gateway.store.score(name), "resting": not gateway.breaker.closed(name)} for name, m in gateway.registry.models.items()}}

    @app.get("/", dependencies=[Depends(local_only)])
    def page():
        return FileResponse(Path(__file__).with_name("page.html"))

    @app.middleware("http")
    async def request_id(request, call_next):
        answer = await call_next(request)
        answer.headers["x-amzn-RequestId"] = uuid.uuid4().hex
        return answer

    return app
