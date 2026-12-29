# Lab 10.1: Your first box

| | |
|---|---|
| **Time** | 2.5 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Docker, your backend from Module 3, lessons 10.1 and 10.2 |
| **You learn** | To write a Dockerfile yourself and to make it small, safe and quick, one step at a time |

First you write it badly. That is on purpose: you should see what each line is worth.

## Step 1: The naive one

In the folder `03-platform-backend/project` create `Dockerfile.first`:

```dockerfile
FROM python:3.13
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD uvicorn app.main:app --host 0.0.0.0 --port 8000
```

```bash
docker build -f Dockerfile.first -t first .
docker image ls first
docker run --rm first ls -a /app
docker run --rm first id
```

Write down: how large? What lies in it that has no business there? As whom does it run?

## Step 2: How long does a comma take?

Change a comment in `app/main.py`, and build again. Watch: `pip install` runs once more. Now change the order:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
```

Build, change a comment, build again. How long now?

## Step 3: How does it stop?

```bash
docker run -d --name first first
time docker stop first
docker inspect first --format '{{.State.ExitCode}}'
docker rm first
```

About ten seconds, and 137. Now write the CMD with brackets, and measure again:

```text
real    0m1.06s
0
```

## Step 4: Make it smaller and safer

Do one after the other and write the size down each time:

1. `python:3.13-slim` instead of `python:3.13`
2. a `.dockerignore` that begins with `*`
3. two stages: install into `/venv` in the first one, copy only this folder into the second one
4. an own user with a number, `USER 10001`

Then compare with ours: `10-docker-kubernetes/project/images/backend.Dockerfile`. Read each comment. What did you do differently, and which one is better?

## Step 5: All five

```bash
cd ../../10-docker-kubernetes/project
./build.sh
```

```text
meridian/backend:dev              371 MB    29 s
meridian/dashboard:dev             90 MB    26 s
meridian/copilot:dev              269 MB    14 s
meridian/agent:dev                391 MB    21 s
meridian/gateway:dev              270 MB    10 s
```

(Depending on the version, Docker shows either the packed or the unpacked size. If you see about 90 instead of 370 MB, it is the packed one.)

Run it a second time. How long does it take now, and why?

## Step 6: Look for secrets, as a thief would

```bash
docker history --no-trunc first | grep -i -E "secret|password|key"
docker run --rm first find / -name ".env*" 2>/dev/null
docker run --rm meridian/backend:dev pip list
```

The last one says `executable file not found`. Why is this good news?

## You are finished when

- [ ] a changed comment builds in a few seconds
- [ ] the container stops in about a second, with exit code 0
- [ ] `id` does not say root
- [ ] your table shows the size after each step

## If something does not work

| What you see | What to do |
|---|---|
| `failed to compute cache key: … not found` | The file is excluded by `.dockerignore`, or you are building from another folder |
| `Permission denied` when it starts | The user 10001 cannot read or write there. Which folder does it need? |
| `no space left on device` | `docker system df`, then `docker system prune` (it asks before it deletes) |
| `uvicorn: not found` in the second stage | `ENV PATH=/venv/bin:$PATH` is missing |

## Clean up

```bash
docker image rm first
```

Next: [Lab 10.2, The whole house](lab-10-2-the-whole-house.md)
