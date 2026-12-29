"""The script that brings releases to the server, with a pretend AWS and a pretend kubectl."""
import importlib.util
import sys
from pathlib import Path

import boto3
import pytest
from moto import mock_aws

SCRIPT = Path(__file__).parent.parent / "modules/server/release.py"
KUBECTL = """
import pathlib, sys
log, words = pathlib.Path(sys.argv[1]), sys.argv[2:]
text = sys.stdin.read() if "-" in words else ""
with log.open("a") as f:
    f.write(" ".join(words[2:]) + "\\n" + text + "\\n")
if "deployments" in words:
    print("deployment.apps/api")
if "status" in words and "BROKEN" in log.read_text().rsplit("kind: Deployment", 1)[-1]:
    sys.exit("error: timed out waiting for the condition")
"""


def release_file(word: str) -> str:
    return f"kind: Namespace\nname: meridian\n---\nkind: Deployment\nimage: {word}\n"


@pytest.fixture
def server(tmp_path, monkeypatch):
    (tmp_path / "kubectl.py").write_text(KUBECTL)
    for name, value in {"REGION": "us-east-1", "PREFIX": "/meridian/live", "MERIDIAN_HOME": str(tmp_path / "home"), "PATIENCE": "2", "AWS_ACCESS_KEY_ID": "x",
                        "AWS_SECRET_ACCESS_KEY": "x", "KUBECTL": f"{sys.executable} {tmp_path / 'kubectl.py'} {tmp_path / 'log'}"}.items():
        monkeypatch.setenv(name, value)
    with mock_aws():
        ssm, s3 = boto3.client("ssm", region_name="us-east-1"), boto3.client("s3", region_name="us-east-1")
        for name, value in {"database-host": "db.example", "cache-url": "none", "registry": "1.dkr.ecr", "releases-bucket": "releases"}.items():
            ssm.put_parameter(Name=f"/meridian/live/{name}", Value=value, Type="String")
        for name in ("database-password", "jwt-secret", "webhook-secret", "demo-password", "swiftship-key", "deskpoint-secret"):
            ssm.put_parameter(Name=f"/meridian/live/{name}", Value=f"secret-{name}", Type="SecureString")
        s3.create_bucket(Bucket="releases")
        for tag, word in {"one": "good", "two": "good", "three": "BROKEN"}.items():
            s3.put_object(Bucket="releases", Key=f"releases/{tag}.yaml", Body=release_file(word))
        spec = importlib.util.spec_from_file_location("release", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        monkeypatch.setattr(module, "visit", lambda path: 401 if path == "/api/auth/me" else 200)
        module.ssm, module.log = ssm, lambda: (tmp_path / "log").read_text()
        yield module


def current(server) -> str:
    return server.ssm.get_parameter(Name="/meridian/live/current-release")["Parameter"]["Value"]


def test_a_good_release_is_written_down(server, capsys):
    assert server.main("one") == 0
    assert current(server) == "one" and "Release one is running" in capsys.readouterr().out
    order = [server.log().index(word) for word in ("kind: Namespace", "secret-database-password", "delete job prepare", "kind: Deployment", "wait --for")]
    assert order == sorted(order), "first the namespace, then the passwords, then the programs that read them"


def test_a_broken_release_goes_back_to_the_last_good_one(server, capsys):
    server.main("one")
    assert server.main("three") == 1
    said = capsys.readouterr().out
    assert "Release three does not work" in said and "Release one is running again" in said
    assert current(server) == "one", "a new server must never start with the broken one"
    assert "image: good" in server.log().rsplit("kind: Deployment", 1)[1]


def test_without_an_older_release_it_says_so_and_stops(server, capsys):
    assert server.main("three") == 1
    assert "Going back" not in capsys.readouterr().out


def test_an_unknown_number_names_the_known_ones(server):
    with pytest.raises(SystemExit, match='There is no release "nine".*(one|two|three)'):
        server.main("nine")


def test_new_passwords_restart_the_programs(server):
    server.main("one")
    assert "rollout restart" not in server.log()
    server.ssm.put_parameter(Name="/meridian/live/database-password", Value="another", Type="SecureString", Overwrite=True)
    server.main("one")
    assert "rollout restart deployment" in server.log()


def test_a_page_that_does_not_answer_is_a_broken_release(server, monkeypatch, capsys):
    monkeypatch.setattr(server, "visit", lambda path: 503)
    assert server.main("one") == 1
    assert "/ answers 503, not 200" in capsys.readouterr().out


def test_no_password_is_printed(server, capsys):
    server.main("one")
    server.main("three")
    assert "secret-" not in capsys.readouterr().out


def test_the_settings_of_a_place_fit_the_kubernetes_files():
    text = (Path(__file__).parent.parent / "k8s/outside-database.yaml").read_text()
    assert "$(DATABASE_HOST)" in text and '"DATABASE_HOST"' in SCRIPT.read_text()
