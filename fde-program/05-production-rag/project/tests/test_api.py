from fastapi.testclient import TestClient

from copilot.api import create_app
from copilot.config import Settings
from copilot.evals import fresh


def test_the_dashboard_contract(copilot, token):
    with TestClient(create_app(copilot)) as web:
        assert web.get("/copilot/health").json()["status"] == "ok"
        web.headers["Authorization"] = f"Bearer {token()}"
        answer = web.post("/copilot/ask", json={"question": "What is the warranty on power banks?"}).json()
        assert "6 months" in answer["answer"] and {"title", "section", "quote"} <= answer["citations"][0].keys()
        assert web.post("/copilot/feedback", json={"trace_id": answer["trace_id"], "helpful": True}).json() == {"thanks": True}
        assert web.post("/copilot/feedback", json={"trace_id": "nope", "helpful": True}).status_code == 404


def test_who_may_ask(copilot, token):
    with TestClient(create_app(copilot)) as web:
        ask = lambda t: web.post("/copilot/ask", json={"question": "Up to what amount can a support agent approve refunds?"}, headers={"Authorization": f"Bearer {t}"})  # noqa: E731
        assert ask("").status_code == ask(token(secret="x" * 40)).status_code == ask(token(minutes=-1)).status_code == 401
        assert ask(token(role="stranger")).status_code == 401
        assert "2,000" in ask(token()).json()["answer"]
        assert ask(token(role="ops")).json()["outcome"] == "not_covered"


def test_nobody_can_empty_the_budget_with_a_loop(settings, token):
    copilot = fresh(Settings(questions_per_minute=2, brain="offline", vector_index=""))
    with TestClient(create_app(copilot)) as web:
        web.headers["Authorization"] = f"Bearer {token()}"
        codes = [web.post("/copilot/ask", json={"question": "warranty?"}).status_code for _ in range(3)]
        web.headers["Authorization"] = f"Bearer {token(name='arjun')}"
        assert codes == [200, 200, 429] and web.post("/copilot/ask", json={"question": "warranty?"}).status_code == 200
