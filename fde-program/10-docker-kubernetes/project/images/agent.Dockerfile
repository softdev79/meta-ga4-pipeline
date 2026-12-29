# The agent of Module 6. The same image also plays the two partner companies: python -m mocks 0.0.0.0        ./build.sh agent
ARG PYTHON=python:3.13-slim
FROM ${PYTHON} AS build
COPY 10-docker-kubernetes/project/images/requirements/agent.txt /tmp/
RUN python -m venv --without-pip /venv && pip --python /venv/bin/python install --no-cache-dir --disable-pip-version-check -r /tmp/agent.txt

FROM ${PYTHON}
RUN python -m pip uninstall --quiet --yes --root-user-action=ignore pip && useradd --uid 10001 --no-create-home meridian && install -d -o 10001 /data
COPY --from=build /venv /venv
WORKDIR /app
COPY 06-agents-integration/project/agent agent
COPY 06-agents-integration/project/mocks mocks
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 AGENT_DATA=/data/agent.db
USER 10001
EXPOSE 8200 8300
HEALTHCHECK --interval=5s --timeout=3s --start-period=20s CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8200/agent/health', timeout=2)"]
CMD ["python", "-m", "agent", "serve", "--host", "0.0.0.0"]
