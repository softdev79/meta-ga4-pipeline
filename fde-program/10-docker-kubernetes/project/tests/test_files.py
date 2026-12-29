"""Rules for all images and all Kubernetes files. They need no cluster and take two seconds, so they can run before every commit.
A rule that a test checks does not need a meeting."""
import re
import subprocess

import pytest
import yaml

from conftest import PROJECT, run

IMAGES = sorted(p for p in (PROJECT / "images").glob("*.Dockerfile"))


@pytest.fixture(scope="module")
def things() -> list[dict]:
    done = run("kubectl", "kustomize", "k8s/overlays/local")
    assert done.returncode == 0, done.stderr
    return [thing for thing in yaml.safe_load_all(done.stdout) if thing]


def pods(things):
    return [(t["metadata"]["name"], t["kind"], t["spec"]["template"]) for t in things if t["kind"] in ("Deployment", "StatefulSet", "Job")]


@pytest.mark.parametrize("image", IMAGES, ids=lambda p: p.stem)
def test_an_image_is_small_locked_and_does_not_run_as_root(image):
    text = image.read_text(encoding="utf-8")
    assert text.count("\nFROM ") + text.startswith("FROM ") == 2, "two stages: one builds, the other one runs"
    assert ":latest" not in text
    assert "HEALTHCHECK" in text
    ignore = image.with_name(image.name + ".dockerignore").read_text(encoding="utf-8").splitlines()
    assert ignore[0] == "*", "first forget everything, then allow what is needed. So a .env file can never get into an image"
    if image.stem == "dashboard.Dockerfile" or "nginx" in text:
        return
    assert re.search(r"^USER \d+$", text, re.M)
    assert re.search(r'^CMD \["', text, re.M), "the form with brackets, otherwise the program never hears the stop signal"
    locked = (PROJECT / "images/requirements" / image.name.replace(".Dockerfile", ".txt")).read_text(encoding="utf-8").splitlines()
    assert all("==" in line for line in locked if line and not line.startswith("#"))


def test_every_container_is_locked_down(things):
    for name, _, template in pods(things):
        spec = template["spec"]
        assert spec["securityContext"]["runAsNonRoot"] is True and spec["automountServiceAccountToken"] is False, name
        for c in spec["containers"]:
            rights = c["securityContext"]
            assert rights["readOnlyRootFilesystem"] and rights["allowPrivilegeEscalation"] is False and rights["capabilities"]["drop"] == ["ALL"], name


def test_every_container_says_what_it_needs_and_whether_it_is_well(things):
    for name, kind, template in pods(things):
        for c in template["spec"]["containers"]:
            assert {"cpu", "memory"} <= c["resources"]["requests"].keys() and "memory" in c["resources"]["limits"], name
            assert not c["image"].endswith(":latest") and ":" in c["image"], name
            if kind != "Job":
                assert "readinessProbe" in c, name
            if "livenessProbe" in c and name == "api":
                assert c["livenessProbe"]["httpGet"]["path"] == "/healthz", "if it asked the database, one slow database would restart all copies at once"


def test_every_service_finds_its_containers(things):
    labels = {name: template["metadata"]["labels"] for name, _, template in pods(things)}
    ports = {name: {p["containerPort"] for c in template["spec"]["containers"] for p in c.get("ports", [])} for name, _, template in pods(things)}
    for service in (t for t in things if t["kind"] == "Service"):
        wanted = service["spec"]["selector"]
        found = [name for name, have in labels.items() if wanted.items() <= have.items()]
        assert found == [service["metadata"]["name"]]
        assert {p["port"] for p in service["spec"]["ports"]} <= ports[found[0]]


def test_the_network_is_closed_first(things):
    policies = {t["metadata"]["name"]: t["spec"] for t in things if t["kind"] == "NetworkPolicy"}
    assert policies["nobody"] == {"podSelector": {}, "policyTypes": ["Ingress", "Egress"]}
    into_db = [rule["podSelector"]["matchLabels"]["app"] for rule in policies["to-db"]["ingress"][0]["from"]]
    assert into_db == ["api", "prepare"]
    door = next(t for t in things if t["kind"] == "Ingress")
    outside = {p["backend"]["service"]["name"] for p in door["spec"]["rules"][0]["http"]["paths"]}
    assert outside == {"api", "copilot", "agent", "dashboard"}, "the gateway, the partners and the database are nobody's business outside"


def test_the_autoscaler_and_the_file_do_not_fight(things):
    api = next(t for t in things if t["kind"] == "Deployment" and t["metadata"]["name"] == "api")
    assert "replicas" not in api["spec"]


def test_a_service_with_a_file_has_one_copy(things):
    for t in things:
        if t["kind"] == "Deployment" and any("persistentVolumeClaim" in v for v in t["spec"]["template"]["spec"]["volumes"]):
            assert t["spec"]["replicas"] == 1 and t["spec"]["strategy"]["type"] == "Recreate", t["metadata"]["name"]


def test_no_secret_is_in_the_files(things):
    assert not [t for t in things if t["kind"] == "Secret"]
    tracked = subprocess.run(["git", "ls-files", "."], cwd=PROJECT, capture_output=True, text=True).stdout.split()
    assert ".env" not in tracked and ".kubeconfig" not in tracked


def test_the_registry_overlay_takes_the_version_from_one_line_each():
    done = run("kubectl", "kustomize", "k8s/overlays/registry")
    assert done.returncode == 0, done.stderr
    images = {line.split("image: ")[1] for line in done.stdout.splitlines() if "image: " in line}
    assert images - {"postgres:17-alpine"} == {f"ghcr.io/YOUR-NAME/meridian/{n}:none-yet" for n in ("backend", "dashboard", "copilot", "agent", "gateway")}


def test_compose_opens_doors_only_on_this_computer():
    services = yaml.safe_load((PROJECT / "compose.yaml").read_text(encoding="utf-8"))["services"]
    for name, service in services.items():
        assert all(str(p).startswith("127.0.0.1:") for p in service.get("ports", [])), name
        assert ":latest" not in service["image"], name
    assert services["db"]["networks"] == ["data"]


# What a module installs for itself, but the image does not need. Everything else must be in the image.
NOT_IN_THE_IMAGE = {
    "backend": ("03-platform-backend", {"pytest", "moto"}),
    "copilot": ("05-production-rag", {"pytest", "httpx2"}),                                                        # httpx2: only for the tests
    "agent": ("06-agents-integration", {"pytest", "moto", "langgraph-checkpoint-aws", "mangum"}),                  # the last two: only on Lambda
    "gateway": ("08-enterprise-ai-architecture", {"pytest", "moto", "httpx2", "numpy", "faiss-cpu", "mangum"}),    # numpy, faiss: only for the experiments
}


@pytest.mark.parametrize("name", NOT_IN_THE_IMAGE)
def test_the_image_knows_every_package_of_the_module(name):
    """This happened to us: the backend got a cache, "redis" went into requirements.txt, and nobody told the image."""
    packages = lambda file: {re.match(r"[\w-]+", line).group().lower().replace("_", "-") for line in file.read_text(encoding="utf-8").splitlines() if re.match(r"\w", line)}
    module, not_needed = NOT_IN_THE_IMAGE[name]
    lists = PROJECT / "images/requirements"
    wanted = packages(PROJECT.parents[1] / module / "project/requirements.txt") - not_needed
    assert wanted == packages(lists / f"{name}.in"), "put it into images/requirements/*.in too, then run ./images/lock.sh"
    assert wanted <= packages(lists / f"{name}.txt"), "run ./images/lock.sh"
