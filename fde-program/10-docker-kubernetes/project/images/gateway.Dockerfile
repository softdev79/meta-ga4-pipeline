# The AI gateway of Module 8.   ./build.sh gateway
ARG PYTHON=python:3.13-slim
FROM ${PYTHON} AS build
COPY 10-docker-kubernetes/project/images/requirements/gateway.txt /tmp/
RUN python -m venv --without-pip /venv && pip --python /venv/bin/python install --no-cache-dir --disable-pip-version-check -r /tmp/gateway.txt

FROM ${PYTHON}
RUN python -m pip uninstall --quiet --yes --root-user-action=ignore pip && useradd --uid 10001 --no-create-home meridian && install -d -o 10001 /data
COPY --from=build /venv /venv
WORKDIR /app
COPY 08-enterprise-ai-architecture/project/gateway gateway
COPY 08-enterprise-ai-architecture/project/evals evals
COPY 08-enterprise-ai-architecture/project/models.json 08-enterprise-ai-architecture/project/features.json ./
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 GATEWAY_DATA=/data/gateway.db
USER 10001
EXPOSE 8400
HEALTHCHECK --interval=5s --timeout=3s --start-period=20s CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8400/healthz', timeout=2)"]
CMD ["python", "-m", "gateway", "serve", "--host", "0.0.0.0"]
