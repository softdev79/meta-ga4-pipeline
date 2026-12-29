# Lab 13.5: The ingredients

| | |
|---|---|
| **Time** | 90 minutes |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Docker, Python, Node.js, the images of Module 10 (`10-docker-kubernetes/project/build.sh`), Git |
| **You learn** | To find known holes in the work of others, and secrets in your own |

## Step 1: What is in there?

```bash
cd fde-program/13-security-incident-response/project/scan
pip install pip-audit
./scan.sh parts
```

```text
== All parts of an image (SBOM)
125 parts, for example debian 13.8, adduser 3.152, apt 3.0.4, base-files 13.8+deb13u8
```

Is Redis' Python package in there? Which version?

```bash
python3 -c "
import json
for part in json.load(open('runs/parts-backend.json'))['components']:
    if 'redis' in part['name']: print(part['name'], part.get('version'))"
```

This is the answer to "are we affected?" on the day when the news is loud.

## Step 2: Everything

```bash
./scan.sh all
```

The first run downloads a list of known holes and needs about three minutes. When we wrote this, the last line was `Nothing found.` In your case probably not: new holes become known each day. That is the point of the lab.

For each finding, write one line: which part, how bad, is there a repair, can a visitor reach it, what do you do?

## Step 3: Repair one

If you have a finding, repair it: raise the version in the file with the packages, build, run the tests of the module, scan again. If you have none, make one. An old image is quickly found:

```bash
docker run --rm -v meridian-trivy:/root/.cache aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 image --quiet --severity HIGH,CRITICAL --ignore-unfixed python:3.9-slim
```

How many? Imagine that a client has 40 of these, and nobody has rebuilt them for two years.

## Step 4: A secret, nearly

In a test folder, not here:

```bash
mkdir /tmp/leak && cd /tmp/leak && git init -q
printf 'aws_access_key_id = "AKIA%s"\n' "$(python3 -c 'import random; print("".join(random.choices("ABCDEFGHIJKLMNPQRSTUVWXYZ234567", k=16)))')" > settings.py
git add . && git commit -qm "settings"
echo '# no key here' > settings.py && git commit -qam "remove the key, puh"
docker run --rm -v /tmp/leak:/repo:ro zricethezav/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f git /repo --redact --no-banner -v
```

The file is clean, and the scanner still finds the key: in the first commit. "Remove the key, puh" did not help. (The key is random. It opens nothing.)

## Step 5: The guard

In your own copy of the program:

```bash
./scan.sh hook
```

From now on, each commit is checked first. Try it with a file like the one of step 4: the commit is refused. Take the file out again.

## Step 6: The exceptions

Read `accepted.yaml`. Change one date to yesterday, and run `./scan.sh config`. What happens? This is how an exception ends by itself. Change it back.

## You are finished when

- [ ] You can find a part in the list in a few seconds
- [ ] Each finding has one line with a decision
- [ ] You have seen a deleted secret in the history
- [ ] The guard is on duty

## If something does not work

| What you see | What to do |
|---|---|
| `meridian/backend:dev does not exist here` | Build it: `10-docker-kubernetes/project/build.sh` |
| Trivy cannot download its list | Company network? Try at home, or with the options for your proxy in `TRIVY_OPTIONS` |
| Step 4 finds nothing | Random letters can look too simple by chance. Make a new key and commit again |

## Clean up

```bash
rm -rf /tmp/leak
docker volume rm meridian-trivy
```

Next: [Lab 13.6, 06:25](lab-13-6-0625.md)
