"""Lives on the server as /opt/meridian/release.py. The AWS document "...-release" starts it with one word: the number of a release.

    1 fetch the file of this release               2 give Kubernetes the addresses and passwords of this place
    3 apply it, and wait until all is healthy      4 not healthy? Then go back to the last good release
"""
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.request

import boto3

REGION, PREFIX = os.environ["REGION"], os.environ["PREFIX"]                       # for example us-east-1 and /meridian/live
KUBECTL = os.environ.get("KUBECTL", "k3s kubectl").split() + ["-n", "meridian"]
HOME = pathlib.Path(os.environ.get("MERIDIAN_HOME", "/var/lib/meridian"))
PATIENCE = int(os.environ.get("PATIENCE", "240"))
FRONT_DOOR = os.environ.get("FRONT_DOOR", "http://127.0.0.1")
SECRETS = {"POSTGRES_PASSWORD": "database-password", "JWT_SECRET": "jwt-secret", "WEBHOOK_SECRET": "webhook-secret",
           "DEMO_PASSWORD": "demo-password", "SWIFTSHIP_KEY": "swiftship-key", "DESKPOINT_SECRET": "deskpoint-secret"}
aws = {name: boto3.client(name, region_name=REGION) for name in ("ssm", "s3", "ecr")}


def kubectl(*words, text=None, check=True):
    done = subprocess.run(KUBECTL + list(words), input=text, text=True, capture_output=True)
    if check and done.returncode:
        raise RuntimeError(f"kubectl {words[0]}: {done.stderr.strip()[-600:]}")
    return done


def read_place() -> dict:
    """Terraform wrote these down: the address of the database, the passwords ..."""
    pages = aws["ssm"].get_paginator("get_parameters_by_path").paginate(Path=PREFIX, WithDecryption=True)
    return {p["Name"].rsplit("/", 1)[1]: p["Value"] for page in pages for p in page["Parameters"]}


def fetch(place: dict, tag: str) -> str:
    try:
        return aws["s3"].get_object(Bucket=place["releases-bucket"], Key=f"releases/{tag}.yaml")["Body"].read().decode()
    except aws["s3"].exceptions.NoSuchKey:
        found = aws["s3"].list_objects_v2(Bucket=place["releases-bucket"], Prefix="releases/").get("Contents", [])
        newest = [o["Key"][9:-5] for o in sorted(found, key=lambda o: o["LastModified"], reverse=True)[:5]]
        sys.exit(f'There is no release "{tag}". The newest are: {", ".join(newest) or "none"}')


def settle(place: dict) -> bool:
    """Settings and passwords. True when something is different from last time."""
    login = aws["ecr"].get_authorization_token()["authorizationData"][0]["authorizationToken"]
    settings = {"DATABASE_HOST": place["database-host"]}
    if place.get("cache-url", "none") != "none":
        settings["MERIDIAN_CACHE_URL"] = place["cache-url"]
    passwords = {key: place[name] for key, name in SECRETS.items()}
    things = [
        {"kind": "Secret", "metadata": {"name": "meridian"}, "stringData": passwords},
        {"kind": "ConfigMap", "metadata": {"name": "place"}, "data": settings},
        {"kind": "Secret", "metadata": {"name": "registry"}, "type": "kubernetes.io/dockerconfigjson",
         "stringData": {".dockerconfigjson": json.dumps({"auths": {place["registry"]: {"auth": login}}})}},
        {"kind": "ServiceAccount", "metadata": {"name": "default"}, "imagePullSecrets": [{"name": "registry"}], "automountServiceAccountToken": False}]
    kubectl("apply", "-f", "-", text=json.dumps({"apiVersion": "v1", "kind": "List", "items": [{"apiVersion": "v1", **t} for t in things]}))
    print_now = hashlib.sha256(json.dumps([settings, passwords], sort_keys=True).encode()).hexdigest()
    last = HOME / "place.sha256"
    changed = last.exists() and last.read_text() != print_now
    last.write_text(print_now)
    return changed


def start(release: str, place: dict) -> None:
    parts = release.split("\n---\n")
    kubectl("apply", "-f", "-", text="\n---\n".join(p for p in parts if "kind: Namespace" in p))
    changed = settle(place)
    kubectl("delete", "job", "prepare", "--ignore-not-found")                     # a Job cannot be changed, only made new
    kubectl("apply", "-f", "-", text=release)
    if changed:                                                                   # containers read passwords only when they start
        kubectl("rollout", "restart", "deployment")


def visit(path: str) -> int:
    try:
        return urllib.request.urlopen(FRONT_DOOR + path, timeout=5).status
    except urllib.error.HTTPError as answer:
        return answer.code
    except OSError:
        return 0


def wait() -> None:
    end = time.monotonic() + PATIENCE
    left = lambda: f"--timeout={max(1, int(end - time.monotonic()))}s"  # noqa: E731
    kubectl("wait", "--for=condition=complete", "job/prepare", left())
    for name in kubectl("get", "deployments", "-o", "name").stdout.split():
        kubectl("rollout", "status", name, left())
    for path, right in {"/": 200, "/api/auth/me": 401, "/copilot/health": 200, "/agent/health": 200}.items():     # and what does a visitor see?
        while (seen := visit(path)) != right:
            if time.monotonic() > end:
                raise RuntimeError(f"{path} answers {seen}, not {right}")
            time.sleep(1)


def main(tag: str) -> int:
    HOME.mkdir(parents=True, exist_ok=True)
    began, good = time.monotonic(), HOME / "good.json"
    before = json.loads(good.read_text()) if good.exists() else None
    place = read_place()
    release = fetch(place, tag)
    try:
        start(release, place)
        wait()
    except RuntimeError as trouble:
        print(f"Release {tag} does not work: {trouble}")
        print(kubectl("get", "pods", check=False).stdout)
        if not before:
            return 1
        print(f'Going back to release {before["tag"]} ...')
        start(before["release"], place)
        wait()
        print(f'Release {before["tag"]} is running again. Nothing was lost.')
        return 1
    good.write_text(json.dumps({"tag": tag, "release": release}))
    aws["ssm"].put_parameter(Name=f"{PREFIX}/current-release", Value=tag, Type="String", Overwrite=True)   # a new server starts with this one
    print(f"Release {tag} is running, after {time.monotonic() - began:.0f} s.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
