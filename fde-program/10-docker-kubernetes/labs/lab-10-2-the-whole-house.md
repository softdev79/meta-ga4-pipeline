# Lab 10.2: The whole house

| | |
|---|---|
| **Time** | 2.5 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The five images from lab 10.1, 4 GB of free memory, lesson 10.3 |
| **You learn** | To start a whole system with one command, to look inside, and to test it with three copies |

## Step 1: Start

```bash
cd fde-program/10-docker-kubernetes/project
./secrets.sh
docker compose up -d --wait
```

```text
Wrote .env. Log in to the dashboard as priya with the password …
```

Open http://localhost:8080. It is everything from Module 3 to 8, in one place. Log in, place an order, ask the copilot, let the agent refund something.

```bash
docker compose ps
docker compose logs -f api
```

## Step 2: Who sees whom?

```bash
docker compose exec dashboard sh -c 'wget -qO- -T2 http://db:5432'
docker compose exec api python -c "import socket; print(socket.create_connection(('db', 5432), 2))"
docker compose exec api sh -c 'touch /app/x'
docker compose exec api python -c "import urllib.request as u; u.urlopen('https://example.com', timeout=3)"
```

For each line first write down what you expect. Then check it, and find the line in `compose.yaml` that is responsible. (The last one is a surprise: `api` sits in two networks.)

## Step 3: Turn the lights on

```bash
docker compose --profile watch up -d
```

http://localhost:3000. Click around in the shop and watch the board. Then make a storm:

```bash
export MERIDIAN_DEMO_PASSWORD=$(grep DEMO .env | cut -d= -f2)
python3 tools/knock.py http://127.0.0.1:8080 --seconds 60
```

![Three copies and a storm](../images/screen-grafana.jpg)

Which panel would you show to Priya, and which one to Harish?

## Step 4: Three copies

```bash
docker compose up -d --scale api=3 --wait
pip install -r tests/requirements.txt
python3 tools/live_check.py http://127.0.0.1:8080
```

```text
10 new orders, 9 open dashboards: 90 of 90 messages arrived, 0 arrived twice
```

Then try it with the copilot: `--scale copilot=2`. Ask questions, give thumbs up and down, and look at the list for Sofia. What is strange? (Lesson 10.7.) Go back to one.

## Step 5: Somebody dies

While `knock.py` is running in one terminal, in another one:

```bash
docker compose kill -s KILL api
docker compose ps
```

What do the visitors see? Does it come back? Compose restarts a program that has *crashed*, but after a `kill` by you it stays away. Bring it back with `up -d`. Remember this for tomorrow, when Kubernetes does it.

## Step 6: What stays?

```bash
docker compose down && docker compose up -d --wait
```

Is your order still there? And now, on purpose:

```bash
docker compose down -v && docker compose up -d --wait
```

What did the `-v` do?

## You are finished when

- [ ] you have used the whole shop at port 8080
- [ ] 90 of 90 messages with three copies
- [ ] you can say for each of the nine containers what it is there for and whether it remembers something
- [ ] you have lost the data once on purpose

## If something does not work

| What you see | What to do |
|---|---|
| `Run ./secrets.sh first` | Do so |
| `port is already allocated` | Something runs on 8080. `PORT=8090 docker compose up -d` |
| `password authentication failed for user "meridian"` | The database was created with an old password. `docker compose down -v` (deletes the data) |
| One container restarts again and again | `docker compose logs NAME`. Often too little memory: give Docker Desktop 4 GB |

## Clean up

```bash
docker compose --profile watch down
```

Next: [Lab 10.3, The helmsman](lab-10-3-the-helmsman.md)
