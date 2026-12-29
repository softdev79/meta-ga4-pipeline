# Lesson 10.2: A small, safe box

*Reading: 10 minutes. You need: lesson 10.1.*

Your first image works. It has more than a gigabyte, runs as root, contains your `.env` with all passwords, and needs ten seconds to stop. Congratulations, it is exactly like most images in the world.

Let us repair it, one after the other. Each repair is one or two lines.

## Leave at home what you do not need

`docker build` first sends the folder to Docker: your notes, `.git`, 200 MB of `node_modules`, and `.env`. A file called `.dockerignore` stops this. Ours begins with a star:

```text
*
!03-platform-backend/project/app
!10-docker-kubernetes/project/images/requirements
```

"Nothing. Except these." The other way round, "everything except for .env", works until somebody creates `.env.backup`. You know this idea: the firewall in Module 9 did the same.

## Two kitchens

To build the dashboard you need Node.js and 200 MB of packages. To show it you need five small files. So we use two stages:

```dockerfile
FROM node:22-alpine AS build
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.30-alpine
COPY --from=build /src/dist /usr/share/nginx/html
```

In the first kitchen we cook. In the second one there is only the plate. The finished image has 90 MB instead of several hundred. It loads faster, but that is not the main thing: **what is not in the box cannot be attacked.**

A true story from our own kitchen: the scanner of Module 13 looked at our finished images and found known holes. Not in our code, and not in our packages, but **inside pip**, the program that installs packages. It was still in there, and nobody needed it any more. Now it is removed.

## Not as root

Without a word from you, the program in the container runs as root. If somebody breaks out of it, they are root outside, too.

```dockerfile
RUN useradd --uid 10001 --no-create-home meridian
USER 10001
```

Why the number and not the name? Because Kubernetes can check a number: "Is it 0? Then I do not start it." With a name it cannot know.

And nobody must be able to write into the program:

```text
$ docker compose exec api sh -c 'touch /app/x'
touch: cannot touch '/app/x': Read-only file system
```

One line (`read_only: true`), and a thief cannot leave anything behind. Only `/tmp` is open, and it is empty after each start.

## Stopping is a feature

```dockerfile
CMD ["uvicorn", "app.main:app", ...]      # with brackets
CMD uvicorn app.main:app ...              # without
```

It looks like a question of style. We measured it:

| | Stops after | Exit code |
|---|---|---|
| With brackets | 1.06 s | 0, all requests finished |
| Without | 10.15 s | 137, killed |

Without brackets Docker starts a **shell**, and the shell starts your program. "Please stop" arrives at the shell, which does not pass it on. After ten seconds Docker loses its patience and takes `kill -9` (you remember: the chair is pulled away). At each release some customers lose their order in the middle.

## The same tomorrow

`pip install fastapi` gives you something different today than in three months. So we have two files:

- `backend.in`: what we *want*. "fastapi, some 0.170".
- `backend.txt`: what we *got*. Each package with its exact number, also those that come along.

The image is built from the second one. The same commit gives the same box, in a year, too. `./lock.sh` renews it, on purpose, and then you test.

## Is it healthy?

```dockerfile
HEALTHCHECK CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/readyz')"]
```

"The process is running" does not mean "it works". Docker now asks every five seconds, and others can wait for the answer. (No `curl` in the image? Right. It is not needed, so it is not there. Python can do it.)

## Try it

Look into an image, as a stranger would:

```bash
docker history --no-trunc meridian/backend:dev | head
docker run --rm meridian/backend:dev id
docker run --rm meridian/backend:dev pip list
```

What does the last one say, and why is this good?

## What goes wrong

- **The order of COPY.** `COPY . .` before `npm ci`, and each build takes minutes.
- **A key as `ARG` or `ENV`.** `docker history` shows it to everybody.
- **A package is missing in the locked list.** It works on your computer, because there it is installed from last year. It happened to us with `redis`. The build in a clean box found it. That is what it is for.

## Remember

- `.dockerignore` begins with a star.
- Cook in one stage, serve in the other. Not as root, not writable.
- Brackets around the CMD, or your program never hears "please stop".

## Check yourself

**1. Why does a smaller image also make you safer?**

<details>
<summary>Answer</summary>

Each program in it can have holes, and a thief can use it as a tool. What is not there does not need repairing.

</details>

**2. A container always needs exactly ten seconds to stop. What do you suspect?**

<details>
<summary>Answer</summary>

The signal to stop does not reach the program, usually because a shell stands in between. Use the form with brackets.

</details>

**3. Why do we have both a `.in` and a `.txt` file?**

<details>
<summary>Answer</summary>

`.in` says what we want, `.txt` says exactly what we got, with all packages behind it. Building from `.txt` gives the same image every time.

</details>

Next: [Lesson 10.3, Nine boxes, one command](03-nine-boxes-one-command.md)
