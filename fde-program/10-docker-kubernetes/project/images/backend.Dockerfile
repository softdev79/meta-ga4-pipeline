# The backend of Module 3.   ./build.sh backend
# Two stages: the first one installs, the second one gets only the result. What is not in the image cannot be attacked.
ARG PYTHON=python:3.13-slim
FROM ${PYTHON} AS build
COPY 10-docker-kubernetes/project/images/requirements/backend.txt /tmp/
# This layer changes only when the list of packages changes. So a change in our code builds in two seconds.
RUN python -m venv --without-pip /venv && pip --python /venv/bin/python install --no-cache-dir --disable-pip-version-check -r /tmp/backend.txt

FROM ${PYTHON}
# The finished image never installs anything, so pip can go. The scanner of Module 13 found old packages with known holes inside pip.
RUN python -m pip uninstall --quiet --yes --root-user-action=ignore pip && useradd --uid 10001 --no-create-home meridian
COPY --from=build /venv /venv
WORKDIR /app
COPY 03-platform-backend/project/app app
COPY 01-fde-launchpad/project/legacy-db/meridian_data.py data/
ENV PATH=/venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MERIDIAN_DATA_DIR=/app/data
# A number, not a name: Kubernetes can then check that it is not root.
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=3s --start-period=20s CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/readyz', timeout=2)"]
# The form with brackets starts uvicorn directly. The form without brackets starts a shell in between, and that shell swallows the stop signal.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
