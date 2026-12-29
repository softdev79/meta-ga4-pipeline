# Lab 4.2: When the line breaks

| | |
|---|---|
| **Time** | 75 minutes |
| **Cost** | Nothing |
| **AWS services** | None |
| **You need** | Lab 4.1, lessons 4.4 to 4.6 |
| **You learn** | To see what happens between browser and server, and what a page must do on a bad day |

Start backend, dashboard and simulator as in lab 4.1. Sign in as `arjun`. Open the tools with F12 and choose the tab **Network**.

## Step 1: Read the letters

Choose the filter **WS** (or *Socket*) and reload the page. There is one line, `ws`. Click on it, then on **Messages**. You see the letters going both ways:

```text
↑ {"token":"eyJhbGciOi...","after":0}
↓ {"type":"ready","last_id":412,"reset":true}
↓ {"id":413,"type":"order.placed","order_id":106014,...}
```

Look at the address of the line. Is your token in it? Why is that important? (Lesson 3.7.)

## Step 2: One refresh for many events

Filter on **Fetch/XHR** and look at `kpis`. Now the simulator at full speed:

```bash
python -m app.simulate --rate 20 --seconds 20
```

Count: how many events per second come in, and how often is `kpis` loaded? You should see about twenty events a second, and `kpis` about once.

## Step 3: Pull the plug

Stop the **backend** with Ctrl+C. Look at three things:

1. The word at the top changes to **Reconnecting**.
2. The numbers are still there. Arjun can go on reading.
3. In the Network tab new tries appear. Write down the pauses between the first five. They grow, and no two of you will have the same ones.

Now click on *Orders → packed*. What does the page say? After how long? (It tries three more times before it gives up.)

Start the backend again. Take your hands off the keyboard. Within half a minute the page must be **Live** again, without a reload.

## Step 4: Nothing is lost

1. Let the simulator run slowly: `--rate 1 --seconds 120`.
2. In the Network tab choose **Offline** for 30 seconds. Then go back to *No throttling*.
3. Look at the new `ws` line, *Messages*. What number stands in `after`? What comes directly behind `ready`?

If *Offline* does not cut an open line in your browser, stop and start the backend instead. The events lie in the database, so they survive that.

## Step 5: Somebody else was faster

Open a second, **private** window and sign in as `sofia`. In both windows open the **same** paid order.

1. In Arjun's window choose *Offline*.
2. Sofia presses **Cancel order**.
3. Arjun goes online and presses **Start picking** as fast as you can.

![The conflict](../images/screen-conflict.jpg)

If you were too slow, the button had already disappeared, because the live event was faster. That is the normal case. Try it again until you see the message once.

Then look at the answer of `status` in the Network tab: `409`, and the code `order_changed`.

## Step 6: Find the weak place

Every program has some. Try to make the page tell a lie for longer than 30 seconds: something on the screen that is not true any more, while it says **Live**. Some ideas: the time "5 min ago". Two tabs. A laptop that sleeps. Write down what you tried, and what you found.

## You are finished when

- [ ] you have read the letters of a WebSocket
- [ ] you know how often `kpis` is loaded with 20 events a second, and why
- [ ] the page came back by itself after the backend was away
- [ ] you have seen "changed by someone else", and you can say which number made it possible

## If something does not work

| What you see | What to do |
|---|---|
| No line `ws` | The tab must be open **before** you load the page. Press F5 |
| Two lines `ws` right after the start | Normal in development. React starts effects twice to find missing cleaning. One of them is closed at once |
| Sofia has no button *Cancel order* | The order is already shipped. Take one with the status *paid* |
| It stays on "Reconnecting" | The pauses go up to 30 seconds. If it takes longer, look into the window of the backend |

## Clean up

Stop everything with Ctrl+C.

Next: [Lab 4.3, A small box, done properly](lab-4-3-a-small-box.md)
