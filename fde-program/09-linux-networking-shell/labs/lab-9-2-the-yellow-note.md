# Lab 9.2: The yellow note

| | |
|---|---|
| **Time** | 3 hours |
| **Cost** | 0 |
| **AWS services** | none |
| **You need** | Docker, lessons 9.1 to 9.4 and 9.7 |
| **You learn** | To understand an unknown server, close its doors, and make a real service out of a program |

`shop-1` is a complete Linux server in a container, with its own systemd, SSH and firewall. It has all the mistakes that three years without an owner bring. You are root on it. If you break it, it takes ten seconds to get a new one.

## Step 1: Go in

```bash
cd fde-program/09-linux-networking-shell/project
./practice-host/up.sh
```

```text
The server "shop-1" is running. You are root on it. Leave it with: exit
```

The first time takes some minutes, since the image must be built. The folder of the project is there as `/kit`.

## Step 2: Ten minutes, only looking

Take the [template for a server page](../templates/server-page.md) and fill it in. Use the six questions of lesson 9.1. Change nothing!

Find out: which system is it? Who can log in? What listens on port 9000, and what does it give away? (Try `curl localhost:9000`.) What starts by itself?

Write down at least five things that surprise you **before** you go on.

## Step 3: Measure

```bash
cd /kit
ops-kit/audit.sh --allow "22 8000"
```

12 findings. How many of them had you found yourself? For each one write a sentence: what could a stranger do with it? This sentence is what Harish needs, not the word "FAIL".

## Step 4: Look first, then change

```bash
ops-kit/harden.sh --allow "22 8000" | less
ops-kit/harden.sh --allow "22 8000" --apply
```

Read the dry run completely. At the end of the second one it asks: "Open a SECOND terminal and log in. Does it work?" In a second terminal on your computer: `./practice-host/up.sh shell`. Then type `yes`.

What would have happened if you had closed the window?

## Step 5: What a machine must not decide

```bash
ops-kit/audit.sh --allow "22 8000"
```

Four findings are still there. Repair them by hand. Before each one, answer: who could need it, whom would I ask?

<details>
<summary>One way</summary>

```bash
systemctl disable --now old-share.service        # port 9000
sed -i '/^support2:/d' /etc/passwd /etc/shadow   # the second root. userdel refuses, as the number 0 is "in use"
rm /etc/sudoers.d/90-shopadmin                   # root without a password
chmod 755 /usr/local/bin/cleanup.sh              # changed by everybody, started by root
```

</details>

At the end:

```text
0 findings
```

And once more `harden.sh --apply --yes --allow "22 8000"`: "Nothing to do. This server already follows the rules."

## Step 6: The shop

`/srv/shop/shop.py` is the shop, and nobody has started it since the last restart. Start it by hand and look at it in the second terminal:

```bash
python3 /srv/shop/shop.py
curl localhost:8000          # 12000 orders
curl localhost:8000/crash    # a bug that a visitor can reach
```

It is gone. Now write `/etc/systemd/system/shop.service` so that

- it starts with the server,
- it comes back after a crash, but not more than five times in a minute,
- it takes its settings from `/srv/shop/shop.env`,
- it does not run as root.

```bash
systemctl daemon-reload && systemctl enable --now shop
curl localhost:8000/crash; sleep 4; curl localhost:8000
```

```text
12000 orders
```

Then build the fence of lesson 9.4 around it, one line at a time:

```bash
systemd-analyze security shop | tail -1
```

Under 5 is good. Our solution is in `practice-host/solution/shop.service` and gets 3.5. Look at it only when yours runs.

## Step 7: A real restart

```bash
exit
docker restart practice && sleep 5
./practice-host/up.sh shell
curl localhost:8000
```

Is the shop there? The firewall? (`nft list ruleset`) This is the only test that counts.

## You are finished when

- [ ] your server page is full, and Harish could understand it
- [ ] the audit shows 0 findings, also after a restart
- [ ] the shop survives a crash and a restart
- [ ] its mark is under 5

## If something does not work

| What you see | What to do |
|---|---|
| `harden.sh` stops with `apt-get install … ended with code 100` | The container has no internet. Then the firewall is **not** switched on, see lesson 9.7. Check VPN or proxy, and run it again |
| `Failed at step USER` or `Permission denied` in `journalctl -u shop` | With `DynamicUser` the program can only read what everybody may read. Look at the rights of `shop.db` |
| `start request repeated too quickly` | Five crashes. `systemctl reset-failed shop`, then start it |
| `up.sh` hangs at the start | Docker Desktop: give it 2 GB memory. Delete the server with `up.sh down` and try again |

## Clean up

Keep it for lab 9.4. Or: `./practice-host/up.sh down`

Next: [Lab 9.3, Eight tickets](lab-9-3-eight-tickets.md)
