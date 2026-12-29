# The support copilot of Module 5.   ./build.sh copilot
ARG PYTHON=python:3.13-slim
FROM ${PYTHON} AS build
COPY 10-docker-kubernetes/project/images/requirements/copilot.txt /tmp/
RUN python -m venv --without-pip /venv && pip --python /venv/bin/python install --no-cache-dir --disable-pip-version-check -r /tmp/copilot.txt

FROM ${PYTHON}
RUN python -m pip uninstall --quiet --yes --root-user-action=ignore pip && useradd --uid 10001 --no-create-home meridian && install -d -o 10001 /data
COPY --from=build /venv /venv
WORKDIR /app
COPY 05-production-rag/project/copilot copilot
COPY 05-production-rag/project/policies policies
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 COPILOT_TRACES=/data/traces.db
# The search index is a part of the image. So a version of the image always answers with the same version of the policies.
RUN python -m copilot ingest
USER 10001
EXPOSE 8100
HEALTHCHECK --interval=5s --timeout=3s --start-period=20s CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8100/copilot/health', timeout=2)"]
CMD ["python", "-m", "copilot", "serve", "--host", "0.0.0.0"]
