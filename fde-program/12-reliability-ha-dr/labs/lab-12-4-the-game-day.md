# Lab 12.4: The game day

| | |
|---|---|
| **Time** | 3 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | The cluster from [lab 10.3](../../10-docker-kubernetes/labs/lab-10-3-the-helmsman.md), lesson 12.8. Two or three friends make it better |
| **You learn** | To break a system on purpose, with a sentence, a clock and a way back |

## Step 1: Everything healthy?

```bash
cd fde-program/10-docker-kubernetes/project
./cluster.sh up                     # if it is not running
export KUBECONFIG=$PWD/.kubeconfig
kubectl -n meridian get pods
```

All of them `Running`. (`prepare` is `Completed`, it had only one job.) Do not start otherwise. The tool checks it too.

## Step 2: What do you believe?

```bash
cd ../../12-reliability-ha-dr/project/gameday
python gameday.py list
```

Seven experiments. Take the [report template](../templates/game-day-report.md) and write **your own** sentence for each one, with a number in it, *before* you start. "It will probably work" is not a sentence. "Orders are away for less than 10 seconds" is one.

## Step 3: The first one

Give out the roles: one breaks, one watches the clock, one plays the customer in the browser at `http://127.0.0.1:8088`.

```bash
python gameday.py 3
```

```text
3. The database dies
   We believe: No orders for less than 30 seconds, then everything is back without a person.
   broken now ...
   website          no trouble                     0 of  56 visits failed   slowest     9 ms
   look at orders     5.2 s without an answer     25 of  56 visits failed   slowest    18 ms
   place an order     5.2 s without an answer     25 of  56 visits failed   slowest    33 ms
   copilot          no trouble                     0 of  56 visits failed   slowest    13 ms
   agent            no trouble                     0 of  56 visits failed   slowest     7 ms
   As we believed.
```

What did the person at the browser really see? This belongs in the report too. "5.2 seconds without an answer" and "the page showed an empty list, as if there were no orders" are two different things.

## Step 4: All of them

One after the other, with a pause to write. (`python gameday.py all` does it alone in about five minutes. But then you learn only half.)

Number 7 switches off the whole server. Tell people who use the cluster at the moment.

## Step 5: The second try

```bash
python gameday.py 3 --again
```

Now the app of the customer tries a second time, after a short random pause, with the same key. In our run there were still 21 failures instead of 25.

So the second try hardly helped. Why? A pause of 0.3 seconds is good against a hiccup, but not against five seconds. What would you tell the people who build the app: which pauses, how many tries, and what does the customer see in the meantime?

## Step 6: Your own experiment

Now without the tool. Choose one, write down the sentence, the way back, and the time limit. Then do it by hand with `kubectl`:

- Somebody deletes the *service* `api`, not the pods
- The copilot gets a wrong address for the model
- The disk of the database is full (careful: only on your own computer!)
- Two releases within the same minute

## Step 7: The report

```bash
python gameday.py report
```

It gives you the table. The rest you write yourself: the two most important findings, who repairs them, until when. Look at [our example](../templates/examples/game-day-report-november.md), where the shop was dark for 45 seconds, although we had broken something for only 20.

Then **do the repair**, and the same experiment again. A game day without this last step was only a show.

## Step 8: The table-top

An hour without a computer. One of you reads this aloud, slowly:

> *"Friday, 21:10, two weeks before Black Friday. Kavya calls: customers pay, and then see an error. PaySwift says that everything is fine with them. The dashboard is green. What do you do?"*

After ten minutes the reader adds: *"By the way: there was a small release at 20:55."* After twenty: *"A journalist calls."*

Write down each moment in which nobody knew something: a phone number, a password, who may decide.

## You are finished when

- [ ] Seven experiments with your own sentences, written before
- [ ] One experiment of your own
- [ ] One finding repaired and tried again
- [ ] A list of what nobody knew at the table

## If something does not work

| What you see | What to do |
|---|---|
| `Not everything is healthy, so we do not start` | It names the door. `kubectl -n meridian get pods`, wait, look at the logs |
| `kubectl …` and an error about the connection | Is `KUBECONFIG` set? Is the cluster running? |
| After an experiment something stays broken | `kubectl -n meridian get deploy,networkpolicy`, then `./cluster.sh deploy` brings everything back to the plan |
| 7 cannot be done | It needs the cluster of `cluster.sh` in Docker, not k3s on a server |

## Clean up

```bash
docker stop meridian-k3s          # the cluster sleeps. ./cluster.sh up wakes it up again
```

Next: [Lab 12.5, Two regions](lab-12-5-two-regions.md)
