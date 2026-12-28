"""python -m mocks      starts both partners on port 8300. MOCK_TROUBLE=0.3 python -m mocks     makes 30% of the calls fail.
Inside a container (Module 10):   python -m mocks 0.0.0.0"""
import sys

from agent.calling import Caller, PartnerSaidNo
from agent.config import Settings
from agent.partners import Backend
from mocks.app import create

settings = Settings()
backend = Backend(Caller("Meridian", settings.backend_url), settings.password)


def find_order(order_id: int):
    """The partners know our parcels because we sent them. The mock simply looks into our backend."""
    try:
        return backend.order(order_id)
    except PartnerSaidNo:
        return None


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create(find_order), host=sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1", port=8300, log_level="warning")
