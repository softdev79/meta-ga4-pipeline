# Lesson 10.3: Nine boxes, one command

*Reading: 10 minutes. You need: lesson 10.2.*

A new colleague starts on Monday. "How do I get Meridian running on my laptop?" You open the notes. Start the database. Start the backend, wait. Then the copilot, in another terminal. The agent, with these four variables. It has eleven steps, and step seven is wrong since March.

In the evening it runs. Almost.

With **Docker Compose** the answer is one line, and it takes 18 seconds:

```bash
docker compose up -d --wait
```

## A plan instead of a list of steps

`compose.yaml` does not say what you must *do*, but how it should *be*:

![The whole of Meridian](../images/compose.png)

```yaml
  api:
    image: meridian/backend:dev
    environment: *backend-settings
    networks: [front, data]
    depends_on: {prepare: {condition: service_completed_successfully}}
    mem_limit: 300m
```

You read: which image, which settings, in which networks, who must be finished first, how much memory. Compose compares this with reality and changes what is different. Remember this sentence. In the next lesson it becomes very large.

## They find each other by name

In the backend stands `@db/meridian`. No address, only `db`. Compose brings its own small telephone book (DNS, lesson 9.5), in which each service has its name.

Here is a trap that costs people days. We started three copies of the backend, and all visitors went to one. Our web server nginx had asked for the address of `api` **once**, at the start, and kept it for ever. One line helps: `resolver 127.0.0.11 valid=2s;`, "ask again every two seconds".

## First the database, then the backend

`depends_on` alone only means: "start it *before*". Not: "wait until it *works*". PostgreSQL starts quickly but needs two seconds before it answers. In these two seconds the backend knocks, gets nothing, and dies.

```yaml
depends_on: {db: {condition: service_healthy}}
```

Now it waits for the health check. But a good program must be able to live without this as well: in real life the database restarts in the middle of the day, and nobody starts the others again in the right order.

## One door

```yaml
  edge:
    ports: ["127.0.0.1:8080:8080"]
```

Only a single one of our containers has `ports`. All others can only be reached from inside. And before it stands `127.0.0.1`: only your computer. You remember the trap from lesson 9.7: Docker goes past the firewall of Linux. `"5432:5432"` in a café, and the whole Wi-Fi can talk to your database.

The database even sits in a second network, `data`, which has no way to the internet. The dashboard does not find it at all:

```text
$ docker compose exec dashboard sh -c 'wget -qO- http://db:5432'
wget: bad address 'db:5432'
```

If somebody breaks into the dashboard, they are standing in a room without a door to the database.

## What changes with three copies

```bash
docker compose up -d --scale api=3
```

"More copies, more power", they say. Then we tested if all open dashboards still hear about new orders:

```text
before the repair:   33 of 90 messages arrived
after it:            90 of 90
```

What had happened? Copy 1 took the order and told **its own** visitors. Those at copy 2 and 3 heard nothing. In Module 3 we wrote the events into the database (outbox), and now each copy looks there. That was the repair.

And one more: with 15 copies starting at the same moment, 10 crashed. All of them saw "the table does not exist yet" and all of them wanted to create it. Now a single container does this before the others start (`prepare`).

**A program that works with one copy does not automatically work with three.** Ask each program: what does it keep in its memory? In a file? Who else would need to know?

## See what they do

```bash
docker compose --profile watch up -d
```

Two more containers. **Prometheus** visits each program every five seconds and writes down its numbers. **Grafana** draws them:

![Grafana with three copies](../images/screen-grafana.jpg)

At the top right: 3 copies, and the gap where we had stopped them. You prepared these numbers in Module 3 with `/metrics`. Here you see for the first time what they are good for.

## Try it

Before you read on: which services of Meridian keep something in a file? What would happen with two copies of them?

## What goes wrong

- **`docker compose down -v`.** The `-v` also deletes the volumes. The data is gone. Without `-v` it stays.
- **You have changed the code, and nothing happens.** You must build the image again. `up` alone takes the old one.
- **Secrets in `compose.yaml`.** They belong into `.env`, and Git must ignore it.

## Remember

- Compose describes how it should be, not what to do.
- "Started" is not "ready". Wait for the health check.
- One door, on `127.0.0.1`. The database in a room of its own.

## Check yourself

**1. The backend sometimes dies at the start with "connection refused". What is missing?**

<details>
<summary>Answer</summary>

It starts before the database answers. Wait with `condition: service_healthy`, and let the program itself try again.

</details>

**2. Why did only 33 of 90 messages arrive with three copies?**

<details>
<summary>Answer</summary>

Each copy only told the visitors connected to itself. The news must go through something that all copies share, here the table in the database.

</details>

**3. What does `127.0.0.1:` in front of a port do?**

<details>
<summary>Answer</summary>

Only programs on the same computer can use it. Without it, Docker opens the port for the whole network, even past your firewall.

</details>

Next: [Lesson 10.4, Say what you want](04-say-what-you-want.md)
