"""Build the whole live environment in a pretend AWS on your own computer. No account, no cost, about two minutes.

    pip install -r requirements.txt
    python rehearse.py              build it, change something by hand, look what Terraform says, take everything away
    python rehearse.py --first      lab 11.1: an empty pretend AWS and the folder first-steps, in a shell of your own
    python rehearse.py --shell      build it, and give me a shell in which "aws" and "terraform" talk to the pretend AWS
    python rehearse.py --eks        the same for the EKS sprint

The pretend AWS (the program is called moto) keeps lists like the real one, but nothing really runs: there is no server you could log in to.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

os.environ.setdefault("MOTO_IAM_LOAD_MANAGED_POLICIES", "true")                 # Amazon's own policies, like AmazonSSMManagedInstanceCore
from moto.elasticache.models import elasticache_backends  # noqa: E402
from moto.moto_proxy import proxy3  # noqa: E402

HERE = Path(__file__).resolve().parent
XML = 'xmlns="http://{}.amazonaws.com/doc/{}/"'
header_policies: dict[str, bytes] = {}
eks_parts: dict[str, dict] = {}
deleted: set[str] = set()


def missing_answers(method: str, host: str, path: str, headers, body: bytes):
    """The few questions that Terraform asks and moto cannot answer yet. Returns None for everything else."""
    text, what = body.decode("utf-8", "replace"), headers.get("X-Amz-Target", "")
    if "cloudfront" in host and "/response-headers-policy" in path:              # the safe headers of modules/edge
        name = path.split("?")[0].split("/response-headers-policy")[1].strip("/").split("/")[0]
        if method == "POST":
            name = f"pretend-{len(header_policies) + 1:04d}"
        if method in ("POST", "PUT"):
            header_policies[name] = re.sub(rb"<\?xml.*?\?>", b"", body)
        if method == "DELETE":
            header_policies.pop(name, None)
            return 204, {}, b""
        if name not in header_policies:
            return 404, {}, f"<ErrorResponse {XML.format('cloudfront', '2020-05-31')}><Error><Code>NoSuchResponseHeadersPolicy</Code></Error></ErrorResponse>"
        answer = f"<ResponseHeadersPolicy><Id>{name}</Id><LastModifiedTime>2026-01-01T00:00:00Z</LastModifiedTime>".encode()
        return 201 if method == "POST" else 200, {"ETag": "E1", "Content-Type": "text/xml"}, answer + header_policies[name] + b"</ResponseHeadersPolicy>"
    if "budgets" in host and what.endswith(("DescribeSubscribersForNotification", "ListTagsForResource")):      # who gets the budget warnings
        return 200, {"Content-Type": "application/x-amz-json-1.1"}, json.dumps({"Subscribers": [{"SubscriptionType": "EMAIL", "Address": "you@example.com"}], "ResourceTags": []})
    if what == "AmazonSSM.GetParameter" and "/aws/service/canonical/" in text:   # the number of the newest Ubuntu image
        return 200, {"Content-Type": "application/x-amz-json-1.1"}, json.dumps({"Parameter": {
            "Name": json.loads(text)["Name"], "Type": "String", "Value": "ami-760aaa0f", "Version": 1, "ARN": "arn:aws:ssm:us-east-1::parameter/ubuntu"}})
    if "eks" in host and (found := re.match(r"(/clusters/[\w-]+/(addons|pod-identity-associations))/?([\w-]*)$", path.split("?")[0])):
        list_of, kind, name = found.groups()
        word = "addon" if kind == "addons" else "association"
        if method == "POST":
            sent = json.loads(text)
            name = sent.get("addonName") or "a-pretend1"
            eks_parts[f"{list_of}/{name}"] = sent | {"addonName": name, "addonVersion": "v1.0.0-eksbuild.1", "status": "ACTIVE", "associationId": name, "clusterName": path.split("/")[2],
                                                      "addonArn": f"arn:aws:eks:us-east-1:123456789012:addon/pretend/{name}", "associationArn": f"arn:aws:eks:us-east-1:123456789012:podidentityassociation/pretend/{name}"}
        part = eks_parts.pop(f"{list_of}/{name}", None) if method == "DELETE" else eks_parts.get(f"{list_of}/{name}")
        if part is None:
            return 404, {"Content-Type": "application/json", "X-Amzn-ErrorType": "ResourceNotFoundException"}, json.dumps({"message": "not there"})
        return 200, {"Content-Type": "application/json"}, json.dumps({word: part})
    if "elasticache" in host and "Action=DescribeCacheClusters" in text and (found := re.search(r"CacheClusterId=([\w-]+)-001", text)):
        return 200, {"Content-Type": "text/xml"}, (f"<DescribeCacheClustersResponse {XML.format('elasticache', '2015-02-02')}><DescribeCacheClustersResult><CacheClusters>"
            f"<CacheCluster><CacheClusterId>{found[1]}-001</CacheClusterId><ReplicationGroupId>{found[1]}</ReplicationGroupId><CacheClusterStatus>available</CacheClusterStatus>"
            f"<Engine>valkey</Engine><EngineVersion>8.0.1</EngineVersion><CacheNodeType>cache.t4g.micro</CacheNodeType><NumCacheNodes>1</NumCacheNodes>"
            f"<CacheSubnetGroupName>{found[1]}</CacheSubnetGroupName></CacheCluster></CacheClusters></DescribeCacheClustersResult></DescribeCacheClustersResponse>")
    if "elasticache" in host and (found := re.search(r"Action=(DeleteCacheSubnetGroup|DescribeCacheSubnetGroups).*?CacheSubnetGroupName=([\w-]+)", text)):
        if found[1].startswith("Delete"):
            deleted.add(found[2])
            return 200, {"Content-Type": "text/xml"}, f"<DeleteCacheSubnetGroupResponse {XML.format('elasticache', '2015-02-02')}/>"
        if found[2] in deleted:
            return 404, {"Content-Type": "text/xml"}, f"<ErrorResponse {XML.format('elasticache', '2015-02-02')}><Error><Code>CacheSubnetGroupNotFoundFault</Code></Error></ErrorResponse>"
    return None


class Answers(proxy3.MotoRequestHandler):
    def parse_request(self, method, host, path, headers, body):
        try:
            answer = missing_answers(method, host, path, headers, body or b"") or super().parse_request(method, host, path, headers, body)
            if b"Action=DeleteReplicationGroup" in (body or b""):                # moto would say "deleting" for ever, and Terraform would wait for ever
                elasticache_backends["123456789012"]["us-east-1"].replication_groups.clear()
            return answer
        except NotImplementedError as missing:
            print(f"The pretend AWS could not answer {method} {host}{path} {headers.get('X-Amz-Target', '')}: {missing}", file=sys.stderr)
            return 501, {}, b"not implemented"


class Door(proxy3.ProxyRequestHandler):
    def log_message(self, *_):
        pass


def pretend_aws() -> dict:
    """Start it, and return the environment in which every program believes that it talks to the real AWS."""
    proxy3.MotoRequestHandler = Answers
    proxy3.info = proxy3.debug = lambda *_: None
    proxy3.error = lambda *trouble: print("the pretend AWS could not answer:", *trouble, file=sys.stderr)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Door)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    door, mine = f"http://127.0.0.1:{server.server_port}", str(Path(proxy3.__file__).parent / "ca.crt")
    clean = {k: v for k, v in os.environ.items() if not re.match(r"(AWS_|no_proxy|NO_PROXY|http|HTTP)", k)}     # above all: not your real AWS keys
    return clean | {"HTTPS_PROXY": door, "https_proxy": door, "AWS_CA_BUNDLE": mine, "AWS_ACCESS_KEY_ID": "pretend", "AWS_SECRET_ACCESS_KEY": "pretend",
                    "AWS_REGION": "us-east-1", "AWS_DEFAULT_REGION": "us-east-1", "AWS_EC2_METADATA_DISABLED": "true", "AWS_PAGER": "", "CHECKPOINT_DISABLE": "1", "TF_IN_AUTOMATION": "1"}


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(line_buffering=True)
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--first", action="store_true")
    ask.add_argument("--shell", action="store_true")
    ask.add_argument("--eks", action="store_true")
    want = ask.parse_args(argv)
    if not shutil.which("terraform"):
        sys.exit("Please install Terraform first: https://developer.hashicorp.com/terraform/install")
    with tempfile.TemporaryDirectory(prefix="meridian-rehearsal-") as folder:
        copy = Path(folder) / "project"                                         # a copy, so that your real state is never touched
        shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfvars", "backend.hcl", "cost", "ci", "k8s"))
        place = copy / ("first-steps" if want.first else "eks-sprint" if want.eks else "live")
        if not want.first:
            (place / "override.tf").write_text('terraform {\n  backend "local" {}\n}\n')
        if not (want.eks or want.first):
            (place / "terraform.tfvars").write_text('alert_email = "you@example.com"\ncache = true\n'
                                                    'github = { owner = "you", repository = "your-repo", owner_id = 1, repository_id = 2 }\n')

        def terraform(*words, env, quiet=False) -> str:
            done = subprocess.run(["terraform", *words], cwd=place, env=env, text=True, stdout=subprocess.PIPE if quiet else None, stderr=subprocess.STDOUT if quiet else None)
            if done.returncode:
                sys.exit(f"{done.stdout or ''}\nterraform {words[0]} stopped. See above.")
            return done.stdout or ""

        cache = Path(os.environ.get("TF_PLUGIN_CACHE_DIR") or Path.home() / ".terraform.d/plugin-cache")     # the AWS plugin is big, so fetch it only once
        cache.mkdir(parents=True, exist_ok=True)
        os.environ |= {"TF_PLUGIN_CACHE_DIR": str(cache), "TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE": "1"}
        terraform("init", "-input=false", "-no-color", env=dict(os.environ), quiet=True)                     # this one talks to the real internet
        env = pretend_aws()
        if want.first:
            print(f'Terraform is ready ("terraform init" is done), and the pretend AWS is empty. Try:\n  terraform plan\n  terraform apply\nYou are in a copy ({place}). "exit" throws everything away.\n')
            subprocess.run([os.environ.get("SHELL", "bash")], cwd=place, env=env)
            return 0
        start = time.monotonic()
        print(terraform("apply", "-auto-approve", "-input=false", "-no-color", env=env, quiet=True)[-1500 if want.eks else -1900:])
        print(f"(built in {time.monotonic() - start:.0f} s)\n")
        if want.shell:
            print(f'Look around, for example:\n  aws ec2 describe-instances\n  terraform state list\n  terraform plan\nYou are in a copy ({place}). "exit" throws everything away.\n')
            subprocess.run([os.environ.get("SHELL", "bash")], cwd=place, env=env)
            return 0
        same = terraform("plan", "-refresh=false", "-input=false", "-no-color", env=env, quiet=True)     # the pretend AWS forgets some details, so compare with our notes
        print("What would a second run change?  " + (re.search(r"No changes[^.]*\.", same) or re.search(r"Plan:.*", same))[0])
        print('(With the real AWS the answer should be "No changes". The pretend one forgets some small details, so Terraform wants to write them again.)')
        if not want.eks:
            import boto3
            os.environ.update({k: env[k] for k in env if k.startswith(("AWS_", "HTTPS_", "https_"))})
            boto3.client("ssm").put_parameter(Name="/meridian/live/database-host", Value="somewhere-else.example.com", Type="String", Overwrite=True)
            print("\nSomebody changes the address of the database by hand. What does Terraform say?")
            drift = terraform("plan", "-input=false", "-no-color", env=env, quiet=True)
            print(re.search(r'  # aws_ssm_parameter.place\["database-host"\].*\n(?:.*\n){0,3}.*insecure_value.*', drift)[0])
            secret = boto3.client("ssm").get_parameter(Name="/meridian/live/database-password", WithDecryption=True)["Parameter"]["Value"]
            state = (place / "terraform.tfstate").read_text()
            print(f'\nIs the password of the database in the state file?  {"YES. That is bad!" if secret in state else "No."}')
        print("\n" + terraform("destroy", "-auto-approve", "-input=false", "-no-color", env=env, quiet=True).strip().splitlines()[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
