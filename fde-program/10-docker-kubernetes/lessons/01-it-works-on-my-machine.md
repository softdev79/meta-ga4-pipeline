# Lesson 10.1: It works on my machine

*Reading: 9 minutes. You need: Module 9 and Docker on your computer.*

Harish wants to run your backend on his server. You send him the folder. An hour later he is standing at your desk.

"It says `ModuleNotFoundError`." You install the packages. "It says that the version of Python is wrong." You install another Python. Now an old report of the finance team does not run any more. It needed the old one.

"But it works on my machine," you say. "Then let us send your machine to the customers," says Harish.

That is a joke. And it is exactly what we are going to do.

## The box

A **container** is a program, together with everything that it needs: its Python, its packages, its files. It does not know what is outside. Two containers can have two different Pythons and never meet.

The idea comes from ships. Before 1956, workers carried sacks, barrels and boxes one by one. A ship lay in the harbour for a week. Then came the steel box with one size for all. The crane does not ask what is inside. Coffee, motorbikes, it is all the same.

For Harish it is the same now: he does not need to know if it is Python or Node.js. He needs one command.

```bash
docker run -d -p 127.0.0.1:8000:8000 meridian/backend:dev
```

## A box is no computer

You know virtual machines: a whole computer with its own Linux inside of yours. It needs a minute to start and gigabytes of memory. A container shares the heart of Linux, the **kernel**, with all others. It is a normal process that has been given blinkers. You built such blinkers yourself in the network lab of Module 9.

| | Virtual machine | Container |
|---|---|---|
| Starts in | a minute | less than a second |
| Memory of our dashboard | hundreds of MB | 5 MB |
| Wall between two of them | very strong | good, but not a safe |

The last line matters. If you run programs of strangers, a container is not enough.

## Image and container

Two words that everybody mixes up at first:

- The **image** is the recipe and the ingredients, frozen. Nobody can change it.
- The **container** is the meal: an image that is running. You can start a hundred from the same image.

If a container is gone, everything that it has written is gone, too. This sounds like a mistake and is an advantage: each start is fresh. What must stay gets its own place, a **volume** (lesson 10.7).

## Layers

An image is made of layers, like a cake. Each line in the recipe, the **Dockerfile**, makes one:

![The layers of our backend](../images/layers.png)

```dockerfile
FROM python:3.13-slim
COPY requirements/backend.txt /tmp/
RUN pip install -r /tmp/backend.txt
COPY 03-platform-backend/project/app app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Docker keeps each layer. If nothing has changed in a line **and in none before it**, it takes the old one. So the order is not a question of taste:

- You change your code ten times a day. The list of packages changes once a month.
- Packages first, code last: a new build takes two seconds.
- The other way round: for each corrected comma, 140 MB are installed again.

**What seldom changes stands at the top.**

## Where images live

You put them into a **registry**, a kind of library: Docker Hub, GitHub, or ECR on AWS. The name says where it comes from and which one it is:

```text
ghcr.io / your-name/meridian/backend : 3fd25fb1a2
registry   name                        tag
```

There is a tag called `latest`. It sounds like "the newest", but it is only a word that somebody has stuck on it. On Monday it is one image, on Tuesday another one. If at night somebody asks "What is running there?", then "latest" is no answer. **We always use the number of the commit.** Then the answer is exact, and you can go back.

## Try it

```bash
docker run --rm python:3.13-slim python -c "import sys; print(sys.version)"
docker run --rm python:3.9-slim python -c "import sys; print(sys.version)"
docker history python:3.13-slim
```

Two Pythons, no conflict, and nothing installed on your computer. Which layer is the largest?

## What goes wrong

- **You change something inside of a running container.** Tomorrow it is started afresh, and it is gone. Change the recipe.
- **You put a password into the image.** Everybody who has the image can read it, even if a later layer deletes the file. The old layer is still there.
- **You use a container as a virtual machine**, with five programs in it. One box, one program. Then you see which one is ill.

## Remember

- A container is a program with everything that it needs.
- What seldom changes stands at the top of the recipe.
- Never `latest`. The tag is the number of the commit.

## Check yourself

**1. What is the difference between an image and a container?**

<details>
<summary>Answer</summary>

The image is the frozen recipe. The container is a running copy of it. One image can run many times.

</details>

**2. You correct one line of code, and the build installs all packages again. What is wrong?**

<details>
<summary>Answer</summary>

The code is copied before the packages are installed. All layers after a change are built again. Copy the list of packages first, install, and then copy the code.

</details>

**3. Why is `latest` a bad tag?**

<details>
<summary>Answer</summary>

It can point to something else every day. Nobody can say later which version was running, and you cannot go back to it.

</details>

Next: [Lesson 10.2, A small, safe box](02-a-small-safe-box.md)
