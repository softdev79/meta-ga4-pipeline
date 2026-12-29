"""The data that the clients give you. Everything is invented, and everybody gets the same rows.

No client says "this column is wrong". You find out when the numbers and the stories do not fit together.
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta

NOW = datetime(2026, 12, 14, 9, 0)


def day(r: random.Random, days: int) -> datetime:
    return NOW - timedelta(days=r.uniform(1, days))


def locked_room(r: random.Random) -> dict[str, list[dict]]:
    """Meridian, week 1: a sample that Harish exported by hand."""
    rows = []
    for n in range(620):
        when, bhiwandi = day(r, 60), r.random() < 0.38
        written = f"{when:%Y-%m-%d}"
        if bhiwandi:                                     # typed by hand, because the scanner is too old
            written = r.choices([f"{when:%d/%m/%Y}", f"{when:%d-%m-%y}", f"31/02/{when:%Y}", "", "tomorrow"], [70, 14, 7, 7, 2])[0]
        rows.append({"order_no": 84_000 + n, "order_date": written, "warehouse": r.choice(["BHI", "BHI", "Bhiwandi", "bhi ", "BHIW"]) if bhiwandi else r.choice(["BLR", "GGN"]),
                     "customer_phone": f"00000{r.randrange(10**5):05}", "amount": f"{r.randrange(199, 24_000)}.00", "state": r.choices(["shipped", "packed", "waiting", "cancelled"], [60, 18, 16, 6])[0]})
    rows += [dict(x) for x in r.sample(rows, 14)]        # exported twice, because the first export stopped in the middle
    r.shuffle(rows)
    return {"export-sample.csv": rows}


def tickets(r: random.Random) -> dict[str, list[dict]]:
    """Meridian, the new ask: one normal week of customer support."""
    topics = {"refund": 27, "return": 19, "where is my order": 26, "damaged": 9, "payment": 8, "address change": 6, "other": 5}
    rows = []
    for n in range(900):
        topic = r.choices(list(topics), list(topics.values()))[0]
        hard = topic in ("refund", "return", "damaged")
        rows.append({"ticket": 500_100 + n, "opened": f"{day(r, 7):%Y-%m-%d %H:%M}", "topic": topic, "language": r.choices(["hi", "en", "mr", "kn"], [41, 38, 12, 9])[0], "minutes_to_answer": max(1, round(r.gauss(14, 5) if hard else r.gauss(4, 1.5))),
                     "asked_a_colleague": "yes" if r.random() < (0.52 if hard else 0.06) else "no", "opened_again": "yes" if r.random() < (0.24 if hard else 0.05) else "no", "wrong_promise_rupees": r.randrange(200, 4_000) if hard and r.random() < 0.03 else 0})
    return {"tickets.csv": sorted(rows, key=lambda x: x["opened"])}


def kestrel(r: random.Random) -> dict[str, list[dict]]:
    """A courier: parcels, scans of the parcels, and phone calls."""
    shipments, scans, calls = [], [], []
    streets = ["Civil Lines", "Dharampeth", "Sitabuldi", "Itwari", "Manish Nagar", "Pratap Nagar", "Wardha Road"]
    for n in range(2_600):
        number, start, poor = f"KS{710_000 + n}", day(r, 30), r.random() < 0.31
        street = r.choice(streets)
        address = r.choice([f"near big temple, {street}", f"{street}, behind school", f"blue gate, {street}", street]) if poor else f"House {r.randrange(1, 240)}, Lane {r.randrange(1, 19)}, {street}"
        tries = 1
        while tries < 4 and r.random() < (0.47 if poor else 0.07):
            tries += 1
        delivered = tries < 4
        shipments.append({"shipment": number, "shop": r.choices(["Soleful", "BookNest", "GreenBasket", "Pixel Point"], [31, 27, 24, 18])[0], "address": address, "phone": "" if r.random() < 0.06 else f"00000{r.randrange(10**5):05}", "cash_on_delivery": r.choice(["yes", "no"]),
                          "tries": min(tries, 3), "result": "delivered" if delivered else "sent back"})
        when = start
        steps = ["picked up", "at hub", "out for delivery"] + ["customer not at home" if r.random() < (0.86 if poor else 0.7) else "address not found", "out for delivery"] * (min(tries, 3) - 1) + (["delivered"] if delivered else ["customer not at home", "sent back"])
        for step in steps:
            when += timedelta(hours=r.uniform(2, 9))
            device = f"scanner-{r.randrange(1, 25):02}"
            wrong_clock = timedelta(hours=5, minutes=30) if device in ("scanner-07", "scanner-19") else timedelta()
            seen = when + timedelta(hours=max(0.1, r.gauss(4.6, 2.2)))         # the scanners send only when they are back in their station
            row = {"shipment": number, "step": step, "scanned_at": f"{when - wrong_clock:%Y-%m-%d %H:%M}", "arrived_at": f"{seen:%Y-%m-%d %H:%M}", "device": device}
            scans += [row] * (2 if r.random() < 0.03 else 1)
    for n in range(1_400):
        kind = r.choices(["where is my parcel", "I give you a better address", "nobody came to my door", "cash and payment", "other"], [44, 27, 17, 7, 5])[0]
        calls.append({"call": n + 1, "time": f"{NOW - timedelta(days=1) + timedelta(minutes=r.uniform(0, 540)):%Y-%m-%d %H:%M}", "about": kind, "language": r.choices(["mr", "hi", "en"], [34, 28, 38])[0], "minutes": round(max(0.5, r.gauss(3.2, 1.1)), 1), "shipment": r.choice(shipments)["shipment"]})
    return {"kestrel-shipments.csv": shipments, "kestrel-scans.csv": sorted(scans, key=lambda x: x["arrived_at"]), "kestrel-calls.csv": sorted(calls, key=lambda x: x["time"])}


def sahyadri(r: random.Random) -> dict[str, list[dict]]:
    """Hospitals: appointments and the short messages that should remind people. No names: ask yourself why not."""
    appointments, reminders = [], []
    for n in range(3_800):
        when = day(r, 45).replace(hour=r.randrange(9, 17), minute=r.choice([0, 15, 30, 45]))
        number, hospital = 31_000 + n, r.choice(["Pune", "Nashik", "Kolhapur", "Satara", "Sangli", "Solapur"])
        sent = (when - timedelta(days=1)).replace(hour=22, minute=r.randrange(28, 55)) if r.random() < 0.83 else (when - timedelta(days=2)).replace(hour=11, minute=r.randrange(60))
        state = r.choices(["delivered", "failed: number not in use", "failed: number belongs to somebody else"], [69, 21, 10])[0]
        good = state == "delivered" and sent.hour < 21
        missed = r.random() < (0.08 if good else 0.19 if state == "delivered" else 0.33)
        called = missed and r.random() < 0.29                # they did call to cancel, but nobody could write it into the system
        appointments.append({"appointment": number, "hospital": hospital, "time": f"{when:%Y-%m-%d %H:%M}", "department": r.choice(["heart", "bones", "eyes", "skin", "children"]), "came": "no" if missed else "yes", "note": "called, line was busy, came to the desk later" if called else "", "seat_given_to_walk_in": "yes" if missed and r.random() < 0.41 else ""})
        reminders.append({"appointment": number, "sent_at": f"{sent:%Y-%m-%d %H:%M}", "state": state})
    return {"sahyadri-appointments.csv": sorted(appointments, key=lambda x: x["time"]), "sahyadri-reminders.csv": reminders}


def bluepeak(r: random.Random) -> dict[str, list[dict]]:
    """Car insurance: claims, and every step of every claim."""
    claims, steps = [], []
    for n in range(1_500):
        number, start = f"BP-{40_000 + n}", day(r, 150) - timedelta(days=30)
        requests = r.choices([0, 1, 2, 3], [39, 34, 19, 8])[0]
        amount = int(min(900_000, 3_000 + r.expovariate(1 / 32_000)))
        now = start
        def step(name: str, days: float, claim: str = number) -> None:
            nonlocal now
            now += timedelta(days=days)
            steps.append({"claim": claim, "step": name, "at": f"{now:%Y-%m-%d %H:%M}"})
        step("reported", 0)
        step("first look", r.uniform(0.5, 2.5))
        for _ in range(requests):
            step("asked for a paper", r.uniform(0.1, 0.6))
            step("paper arrived", r.uniform(6, 17))
        step("checked", r.uniform(0.3, 2.2))
        strange = r.random() < 0.04
        if strange:
            step("sent to fraud team", 0.2)
            step("back from fraud team", r.uniform(4, 16))
        step("approved", r.uniform(0.4, 2.4))
        friday = now + timedelta(days=(4 - now.weekday()) % 7)      # payments are typed in on Fridays, all at once
        now = max(friday.replace(hour=17, minute=r.randrange(60)), now)
        step("paid" if not (strange and r.random() < 0.5) else "refused by a person", 0)
        claims.append({"claim": number, "kind": r.choices(["scratch or dent", "windscreen", "accident", "theft"], [44, 23, 28, 5])[0], "amount_rupees": amount, "came_by": r.choices(["app", "e-mail", "WhatsApp photo", "agent"], [22, 26, 37, 15])[0], "requests_for_papers": requests})
    return {"bluepeak-claims.csv": claims, "bluepeak-steps.csv": steps}


PACKS = {f.__name__: f for f in (locked_room, tickets, kestrel, sahyadri, bluepeak)}


def make(name: str) -> dict[str, list[dict]]:
    return PACKS[name](random.Random(f"fde-{name}"))
