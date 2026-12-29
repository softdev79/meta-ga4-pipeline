"""Makes meridian-cost-model.xlsx: what does Meridian cost, and what does each decision cost?

    python cost/make_cost_model.py [FILE]

Everything in the workbook is a formula. Change a yellow cell, and Excel or LibreOffice calculates the rest.
"""
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

CHECKED = "Dec 2026"
OFFICIAL, OTHER, MEMORY = "official AWS page", "several other websites, they agree", "not checked, look it up"

# name, unit, USD in us-east-1, how many times more in Mumbai, page to check, how sure
PRICES = [
    ("Server m7i-flex.large", "hour", 0.0958, 1.05, "aws.amazon.com/ec2/pricing/on-demand", OTHER),
    ("Server t3.micro", "hour", 0.0104, 1.08, "aws.amazon.com/ec2/pricing/on-demand", OTHER),
    ("Kubernetes control plane (EKS)", "hour", 0.10, 1.00, "aws.amazon.com/eks/pricing", OFFICIAL),
    ("Database db.t4g.micro", "hour, one copy", 0.016, 1.10, "aws.amazon.com/rds/postgresql/pricing", OTHER),
    ("Database db.m7g.large", "hour, one copy", 0.168, 1.42, "aws.amazon.com/rds/postgresql/pricing", OTHER),
    ("Database db.m7g.2xlarge", "hour, one copy", 0.672, 1.42, "aws.amazon.com/rds/postgresql/pricing", "calculated: four times db.m7g.large"),
    ("Database storage", "GB and month, one copy", 0.115, 1.14, "aws.amazon.com/rds/postgresql/pricing", OTHER),
    ("Cache cache.t4g.micro (Valkey)", "hour", 0.0128, 1.05, "aws.amazon.com/elasticache/pricing", OTHER),
    ("Cache cache.t4g.small (Valkey)", "hour", 0.0205, 1.05, "aws.amazon.com/elasticache/pricing", "one other website"),
    ("Cache cache.m7g.large (Valkey)", "hour", 0.1011, 1.05, "aws.amazon.com/elasticache/pricing", "one other website"),
    ("Load balancer", "hour", 0.0225, 1.06, "aws.amazon.com/elasticloadbalancing/pricing", OTHER),
    ("Load balancer, unit of work (LCU)", "hour", 0.008, 1.00, "aws.amazon.com/elasticloadbalancing/pricing", OTHER),
    ("NAT gateway", "hour", 0.045, 1.24, "aws.amazon.com/vpc/pricing", OFFICIAL),
    ("NAT gateway, data", "GB", 0.045, 1.24, "aws.amazon.com/vpc/pricing", OFFICIAL),
    ("Public IPv4 address", "hour", 0.005, 1.00, "aws.amazon.com/vpc/pricing", OFFICIAL),
    ("CloudFront requests from India", "10,000", 0.012, 1.00, "aws.amazon.com/cloudfront/pricing", OTHER),
    ("CloudFront data to India", "GB", 0.109, 1.00, "aws.amazon.com/cloudfront/pricing", "most other websites, some say more"),
    ("CloudFront, plan Business (fixed price)", "month", 200, 1.00, "aws.amazon.com/cloudfront/pricing", "price official, 125 million requests: other websites"),
    ("Disk (EBS gp3)", "GB and month", 0.08, 1.14, "aws.amazon.com/ebs/pricing", OFFICIAL),
    ("Logs (CloudWatch)", "GB written", 0.50, 1.34, "aws.amazon.com/cloudwatch/pricing", MEMORY),
    ("Container images (ECR)", "GB and month", 0.10, 1.00, "aws.amazon.com/ecr/pricing", MEMORY),
    ("Key (KMS)", "month", 1.00, 1.00, "aws.amazon.com/kms/pricing", OFFICIAL),
    ("AI model, text in (Nova Micro)", "million tokens", 0.035, 1.00, "aws.amazon.com/bedrock/pricing", OFFICIAL),
    ("AI model, text out (Nova Micro)", "million tokens", 0.14, 1.00, "aws.amazon.com/bedrock/pricing", OFFICIAL),
]

GENERAL = [  # id, what, unit, value, format, where the number comes from
    ("rate", "Rupees for one US dollar", "INR", 90, "0.00", "An example. Look up the rate of today"),
    ("mumbai", "Use the prices of Mumbai?", "yes / no", "no", "@", "us-east-1 for our labs. A real Indian client: ap-south-1"),
    ("value", "What an average order is worth", "INR", 6700, "#,##0", "Our own training data: average of 5,613 orders"),
    ("margin", "What stays of it after buying and shipping", "share", 0.2, "0%", "A guess. Ask Grace Thomas in Finance"),
    ("person", "One hour of somebody who looks after it", "INR", 1500, "#,##0", "A guess. Ask the client"),
    ("one_copy", "Requests per second that one backend copy can do", "per second", 130, "#,##0", "Your own load test in Module 3 (tools/loadtest.py)"),
    ("busy", "How busy a copy may be at most", "share", 0.6, "0%", "Module 7: above this, waiting times explode"),
    ("writes", "Share of requests that write something", "share", 0.02, "0%", "Module 7. A cache cannot answer these"),
    ("kb", "Size of one answer", "kB", 4, "#,##0", "Module 7"),
    ("tokens_in", "Text for one AI answer: rules, policies, question", "tokens", 900, "#,##0", "Module 8"),
    ("tokens_out", "One AI answer", "tokens", 120, "#,##0", "Module 8"),
    ("commit", "Discount if you promise to use servers for a year", "share", 0.28, "0%", "About. See Savings Plans on the pricing page"),
]
PLACES = ["Lab afternoon", "Normal month", "Black Friday week"]
SCENARIO = [
    ("hours", "How long it runs", "hours", (4, 730, 168), "#,##0", "730 hours are one month, 168 one week"),
    ("orders", "Orders per day", "orders", (0, 20000, 250000), "#,##0", "Discovery with Priya Raman"),
    ("average", "Requests per second, average", "per second", (1, 40, 500), "#,##0", "Module 7"),
    ("peak", "Requests per second, busiest moment", "per second", (5, 120, 2000), "#,##0", "Module 7: 50 times the average on Black Friday"),
    ("cached", "Reading requests that the cache answers", "share", (0, 0.95, 0.95), "0%", "Measured in Module 7. Try 0%!"),
    ("min_copies", "Backend copies at least", "copies", (2, 3, 8), "#,##0", "One can fail. In a hot week you want a reserve"),
    ("per_server", "Backend copies on one server", "copies", (4, 2, 2), "#,##0", "A server has 2 processors, a busy copy needs one"),
    ("others", "Servers for everything else", "servers", (0, 1, 2), "#,##0", "Dashboard, copilot, agent, gateway"),
    ("server", "Kind of server", "name", ("Server m7i-flex.large",) * 3, "@", "A name from the sheet Prices"),
    ("eks", "Kubernetes control planes", "pieces", (0, 1, 1), "#,##0", "0 = k3s on our own server"),
    ("db", "Kind of database", "name", ("Database db.t4g.micro", "Database db.m7g.large", "Database db.m7g.2xlarge"), "@", "A name from the sheet Prices"),
    ("db_copies", "Copies of the database", "copies", (1, 2, 2), "#,##0", "2 = a second one in another zone, ready to take over"),
    ("db_gb", "Size of the database", "GB", (20, 100, 200), "#,##0", "Module 7: about 11 GB of new orders per year"),
    ("cache", "Kind of cache", "name", ("Cache cache.t4g.micro (Valkey)", "Cache cache.t4g.small (Valkey)", "Cache cache.m7g.large (Valkey)"), "@", "A name from the sheet Prices"),
    ("cache_nodes", "Cache servers", "pieces", (1, 2, 2), "#,##0", "Two, because one can fail"),
    ("lb", "Load balancers", "pieces", (0, 1, 1), "#,##0", "In the lab, CloudFront talks to the server directly"),
    ("lcu", "Work of the load balancer", "LCU", (0, 1, 5), "#,##0", "A guess. Later: read it from CloudWatch"),
    ("nat", "NAT gateways", "pieces", (0, 2, 2), "#,##0", "One per zone. The way out for private servers"),
    ("nat_gb", "Data through the NAT gateways", "GB", (0, 50, 20), "#,##0", "A guess"),
    ("ipv4", "Public addresses", "pieces", (1, 4, 4), "#,##0", "Load balancer 2, NAT gateways 2"),
    ("cf_free", "Free amount of CloudFront still there?", "yes / no", ("yes", "yes", "no"), "@", "Every month 10 million requests and 1,000 GB are free"),
    ("disk", "Disk per server", "GB", (30, 30, 30), "#,##0", "Our images and logs need about 12 GB"),
    ("logs", "Logs", "GB", (0, 40, 80), "#,##0", "A guess. Later: read it from CloudWatch"),
    ("images", "Container images", "GB", (2, 5, 0), "#,##0", "For the week: already paid in the month"),
    ("keys", "Encryption keys of our own", "pieces", (0, 1, 0), "#,##0", "The keys that AWS manages are free. Module 13 explains the difference"),
    ("ai", "AI answers per day", "answers", (10, 2000, 8000), "#,##0", "Sofia Khan: about one in ten customers asks something"),
    ("support_min", "Support plan, smallest price", "USD per month", (0, 29, 0), "#,##0", "Business Support+, aws.amazon.com/premiumsupport/pricing"),
    ("support", "Support plan, share of the bill", "share", (0, 0.09, 0.09), "0%", "9% of the first 10,000 USD per month, then 7%"),
    ("people", "Hours of work to look after it", "hours", (0, 20, 40), "#,##0", "A guess, and often the biggest number. Ask Harish Iyer"),
]

GREEN, ORANGE, INK, SLATE, MINT = "0B5D45", "F26B21", "12263A", "5B6B7A", "E3F1EB"
USD, INR = '#,##0.00;(#,##0.00);"-"', '#,##0;(#,##0);"-"'
FONT = "Arial"
NUMBERS_BELOW = {*PLACES, "Value", "us-east-1", "Mumbai costs so many times more", "Used here", "Share of a normal month", "First way", "Second way", "The first costs more by", "US dollars", "Rupees"}


def font(**kw) -> Font:
    return Font(name=FONT, size=kw.pop("size", 10), color=kw.pop("color", INK), **kw)


def put(ws, cell: str, value, fmt: str | None = None, *, kind: str = "", bold: bool = False, wrap: bool = False):
    """kind: input (yellow, blue text), link (green: it comes from another sheet), head, note"""
    c = ws[cell]
    c.value = value
    c.font = font(bold=bold or kind == "head", color={"input": "0000FF", "link": "008000", "head": "FFFFFF", "note": SLATE}.get(kind, INK))
    if kind == "input":
        c.fill = PatternFill("solid", fgColor="FFFF99")
    if kind == "head":
        c.fill = PatternFill("solid", fgColor=GREEN)
    if fmt:
        c.number_format = fmt
    right = kind == "input" and fmt == "@" or kind == "head" and value in NUMBERS_BELOW
    c.alignment = Alignment(vertical="center", wrap_text=wrap or kind == "head", horizontal="right" if right else None if fmt else "left", indent=0 if cell[0] == "A" or right or fmt or kind == "input" else 1)
    return c


def title(ws, text: str, below: str, widths: list[float]) -> None:
    ws.sheet_view.showGridLines = False
    for letter, width in zip("ABCDEFGHIJ", widths):
        ws.column_dimensions[letter].width = width
    ws["A1"].value, ws["A1"].font = text, font(size=18, bold=True, color=GREEN)
    ws.row_dimensions[1].height = 28
    put(ws, "A2", below, kind="note")


def build() -> Workbook:
    wb = Workbook()
    start, inputs, prices, cost, decide = wb.active, *(wb.create_sheet(n) for n in ("Inputs", "Prices", "Cost", "Decisions"))
    start.title = "Start here"

    # ---- Prices ----
    title(prices, "Prices", f"Pay as you go, in US dollars. Checked in {CHECKED}. Prices change: check the page in column F before you show this to a client.", [40, 24, 14, 16, 14, 46, 52])
    for letter, text in zip("ABCDEFG", ("What", "Per", "us-east-1", "Mumbai costs so many times more", "Used here", "Page to check", f"How sure ({CHECKED})")):
        put(prices, f"{letter}4", text, kind="head")
    prices.row_dimensions[4].height = 40
    row_of_price = {}
    for r, (name, unit, usd, factor, page, sure) in enumerate(PRICES, 5):
        row_of_price[name] = r
        put(prices, f"A{r}", name), put(prices, f"B{r}", unit, kind="note")
        put(prices, f"C{r}", usd, "0.0000", kind="input"), put(prices, f"D{r}", factor, "0.00", kind="input")
        put(prices, f"F{r}", page, kind="note"), put(prices, f"G{r}", sure, kind="note")
    last_price = 4 + len(PRICES)
    put(prices, f"A{last_price + 2}", "Mumbai: only the numbers for m7i-flex.large (1.05) and db.m7g.large (1.42) come from a price list. The others are from memory. The lesson is already clear: the same service "
        "is not equally more expensive everywhere.", kind="note")

    # ---- Inputs ----
    title(inputs, "Inputs", "Change only the yellow cells. Column F says where a number comes from. A number without a source is a guess, and the client must know that.", [48, 16, 31, 31, 31, 62])
    put(inputs, "A4", "For everything", kind="head"), put(inputs, "B4", "Unit", kind="head"), put(inputs, "C4", "Value", kind="head")
    put(inputs, "D4", None, kind="head"), put(inputs, "E4", None, kind="head"), put(inputs, "F4", "Where the number comes from", kind="head")
    g = {}
    for r, (key, what, unit, value, fmt, source) in enumerate(GENERAL, 5):
        g[key] = f"Inputs!$C${r}"
        put(inputs, f"A{r}", what), put(inputs, f"B{r}", unit, kind="note"), put(inputs, f"C{r}", value, fmt, kind="input"), put(inputs, f"F{r}", source, kind="note")
    head = 6 + len(GENERAL)
    for letter, text in zip("ABCDEF", ("For each situation", "Unit", *PLACES, "Where the number comes from")):
        put(inputs, f"{letter}{head}", text, kind="head")
    row_of = {}
    for r, (key, what, unit, values, fmt, source) in enumerate(SCENARIO, head + 1):
        row_of[key] = r
        put(inputs, f"A{r}", what), put(inputs, f"B{r}", unit, kind="note"), put(inputs, f"F{r}", source, kind="note")
        for letter, value in zip("CDE", values):
            put(inputs, f"{letter}{r}", value, fmt, kind="input")
    yes_no = DataValidation(type="list", formula1='"yes,no"', allow_blank=False)
    names = DataValidation(type="list", formula1=f"Prices!$A$5:$A${last_price}", allow_blank=False)
    inputs.add_data_validation(yes_no), inputs.add_data_validation(names)
    yes_no.add(g["mumbai"].split("!")[1].replace("$", "")), yes_no.add(f"C{row_of['cf_free']}:E{row_of['cf_free']}")
    for key in ("server", "db", "cache"):
        names.add(f"C{row_of[key]}:E{row_of[key]}")
    inputs.freeze_panes = "C5"

    for r in range(5, last_price + 1):
        put(prices, f"E{r}", f'=IF({g["mumbai"]}="yes",C{r}*D{r},C{r})', "0.0000")
    prices.freeze_panes = "B5"
    price = lambda name: f"Prices!$E${row_of_price[name]}"                                                       # one fixed price
    chosen = lambda cell: f"INDEX(Prices!$E$5:$E${last_price},MATCH({cell},Prices!$A$5:$A${last_price},0))"      # the price of the name in an input cell

    # ---- Cost ----
    title(cost, "Cost", "No typing here: everything is calculated from Inputs and Prices. US dollars, without tax.", [56, 14, 20, 20, 20, 16, 66])
    for letter, text in zip("ABCDEFG", ("Sizes", "Unit", *PLACES, "", "How it is calculated")):
        put(cost, f"{letter}4", text, kind="head")
    i = lambda key, col: f"Inputs!{col}${row_of[key]}"
    part_of_month = lambda col: f"{i('hours', col)}/730"

    sizes = [
        ("behind", "Requests per second that reach the backend, busiest moment", "per second", lambda c: f"={i('peak', c)}*({g['writes']}+(1-{g['writes']})*(1-{i('cached', c)}))", "#,##0", "Everything that writes, and the reading that the cache cannot answer"),
        ("copies", "Backend copies", "copies", lambda c: f"=MAX({i('min_copies', c)},ROUNDUP({c}5/({g['one_copy']}*{g['busy']}),0))", "#,##0", "Requests ÷ what one copy can do, never fewer than the minimum"),
        ("servers", "Servers", "servers", lambda c: f"={i('others', c)}+ROUNDUP({c}6/{i('per_server', c)},0)", "#,##0", "Backend copies ÷ copies per server, plus the servers for everything else"),
        ("requests", "Requests in this time", "millions", lambda c: f"={i('average', c)}*{i('hours', c)}*3600/1000000", "#,##0.0", "Average per second × seconds"),
        ("gb", "Data to the customers", "GB", lambda c: f"={c}8*{g['kb']}", "#,##0", "Requests × size of one answer"),
    ]
    for r, (_, what, unit, formula, fmt, how) in enumerate(sizes, 5):
        put(cost, f"A{r}", what), put(cost, f"B{r}", unit, kind="note"), put(cost, f"G{r}", how, kind="note")
        for col in "CDE":
            put(cost, f"{col}{r}", formula(col), fmt)

    for letter, text in zip("ABCDEFG", ("The bill", "Unit", *PLACES, "Share of a normal month", "How it is calculated")):
        put(cost, f"{letter}11", text, kind="head")
    cost.row_dimensions[11].height = 28
    hours = lambda c: i("hours", c)
    items = [
        ("Servers", lambda c: f"={c}7*{hours(c)}*{chosen(i('server', c))}", "Servers × hours × price"),
        ("Kubernetes control plane", lambda c: f"={i('eks', c)}*{hours(c)}*{price('Kubernetes control plane (EKS)')}", "0 in the lab, because k3s runs on our own server"),
        ("Database", lambda c: f"={i('db_copies', c)}*{hours(c)}*{chosen(i('db', c))}", "Copies × hours × price"),
        ("Database storage", lambda c: f"={i('db_gb', c)}*{i('db_copies', c)}*{price('Database storage')}*{part_of_month(c)}", "GB × copies × price × part of the month"),
        ("Cache", lambda c: f"={i('cache_nodes', c)}*{hours(c)}*{chosen(i('cache', c))}", "Pieces × hours × price"),
        ("Load balancer", lambda c: f"={hours(c)}*({i('lb', c)}*{price('Load balancer')}+{i('lcu', c)}*{price('Load balancer, unit of work (LCU)')})", "Hours × (pieces × price + work × price)"),
        ("NAT gateways", lambda c: f"={i('nat', c)}*{hours(c)}*{price('NAT gateway')}+{i('nat_gb', c)}*{price('NAT gateway, data')}", "Pieces × hours × price, plus the data"),
        ("Public addresses", lambda c: f"={i('ipv4', c)}*{hours(c)}*{price('Public IPv4 address')}", "Pieces × hours × price"),
        ("CloudFront", lambda c: f"=MAX(0,{c}8-IF({i('cf_free', c)}=\"yes\",10,0))*100*{price('CloudFront requests from India')}+MAX(0,{c}9-IF({i('cf_free', c)}=\"yes\",1000,0))*{price('CloudFront data to India')}", "Requests and GB, without the free amount"),
        ("Disks", lambda c: f"={c}7*{i('disk', c)}*{price('Disk (EBS gp3)')}*{part_of_month(c)}", "Servers × GB × price × part of the month"),
        ("Logs", lambda c: f"={i('logs', c)}*{price('Logs (CloudWatch)')}", "GB × price"),
        ("Container images", lambda c: f"={i('images', c)}*{price('Container images (ECR)')}*{part_of_month(c)}", "GB × price × part of the month"),
        ("Encryption keys", lambda c: f"={i('keys', c)}*{price('Key (KMS)')}*{part_of_month(c)}", "Pieces × price"),
        ("AI answers", lambda c: f"={i('ai', c)}*{hours(c)}/24*({g['tokens_in']}*{price('AI model, text in (Nova Micro)')}+{g['tokens_out']}*{price('AI model, text out (Nova Micro)')})/1000000", "Answers × (tokens in × price + tokens out × price)"),
    ]
    first = 12
    for r, (what, formula, how) in enumerate(items, first):
        put(cost, f"A{r}", what), put(cost, f"B{r}", "USD", kind="note"), put(cost, f"G{r}", how, kind="note")
        for col in "CDE":
            put(cost, f"{col}{r}", formula(col), USD)
    last = first + len(items) - 1
    support, bill = last + 1, last + 2
    put(cost, f"A{support}", "Support plan"), put(cost, f"B{support}", "USD", kind="note"), put(cost, f"G{support}", "Share of the bill, but at least the smallest price", kind="note")
    put(cost, f"A{bill}", "AWS bill", bold=True), put(cost, f"B{bill}", "USD", kind="note")
    for col in "CDE":
        put(cost, f"{col}{support}", f"=MAX({i('support_min', col)},{i('support', col)}*SUM({col}{first}:{col}{last}))", USD)
        put(cost, f"{col}{bill}", f"=SUM({col}{first}:{col}{support})", USD, bold=True).fill = PatternFill("solid", fgColor=MINT)
    for r in range(first, bill + 1):
        put(cost, f"F{r}", f"=IF($D${bill}=0,0,D{r}/$D${bill})", '0.0%;-0.0%;"-"')
    after = bill + 2
    for letter, text in zip("ABCDEFG", ("What it means for the shop", "Unit", *PLACES, "", "How it is calculated")):
        put(cost, f"{letter}{after}", text, kind="head")
    means = [
        ("AWS bill in rupees", "INR", lambda c: f"={c}{bill}*{g['rate']}", INR, ""),
        ("People who look after it", "INR", lambda c: f"={i('people', c)}*{g['person']}", INR, "Not on the AWS bill, and easy to forget"),
        ("Orders in this time", "orders", lambda c: f"={i('orders', c)}*{hours(c)}/24", INR, ""),
        ("AWS bill for one order", "INR", lambda c: f"=IF({c}{after + 3}=0,0,{c}{after + 1}/{c}{after + 3})", '0.00;-0.00;"-"', "This is the number for the CTO"),
        ("... as a share of an average order", "share", lambda c: f"={c}{after + 4}/{g['value']}", '0.000%;-0.000%;"-"', ""),
    ]
    for r, (what, unit, formula, fmt, how) in enumerate(means, after + 1):
        put(cost, f"A{r}", what, bold=what.startswith("AWS bill for")), put(cost, f"B{r}", unit, kind="note"), put(cost, f"G{r}", how, kind="note")
        for col in "CDE":
            put(cost, f"{col}{r}", formula(col), fmt, bold=what.startswith("AWS bill for"))
    november = after + 7
    put(cost, f"A{november}", "A month with a Black Friday week in it", bold=True), put(cost, f"B{november}", "USD", kind="note")
    put(cost, f"D{november}", f"=D{bill}*(1-{i('hours', 'E')}/730)+E{bill}", USD, bold=True), put(cost, f"G{november}", "The other weeks as always, plus the hot week", kind="note")
    cost.freeze_panes = "C5"

    # ---- Decisions ----
    title(decide, "Decisions", "What does each decision cost? All numbers follow your inputs. USD per month, or for the Black Friday week where it says so.", [60, 18, 18, 24, 96])
    for letter, text in zip("ABCDE", ("Decision", "First way", "Second way", "The first costs more by", "A sentence for the meeting")):
        put(decide, f"{letter}4", text, kind="head")
    c = lambda name: f"Cost!{name}"
    copies_without = f"ROUNDUP({i('peak', 'E')}/({g['one_copy']}*{g['busy']}),0)"
    servers_without = f"({i('others', 'E')}+ROUNDUP({copies_without}/{i('per_server', 'E')},0))"
    lost_per_minute = f"{i('orders', 'D')}/1440*{g['value']}*{g['margin']}/{g['rate']}"
    money = lambda text: f'TEXT({text},"#,##0")'
    rows = [
        ("Black Friday week: a cache, or more servers without a cache", f"={c('E12')}+{c('E16')}", f"={servers_without}*{hours('E')}*{chosen(i('server', 'E'))}",
         lambda r: f'="Without the cache we need "&{servers_without}&" servers instead of "&{c("E7")}&". And the database would get all the questions: with a cache it also stays alive."'),
        ("A second copy of the database in another zone", f"={c('D14')}+{c('D15')}", f"=({c('D14')}+{c('D15')})/{i('db_copies', 'D')}",
         lambda r: f'="The second copy costs USD "&{money(f"D{r}")}&" per month. One minute without orders costs USD "&{money(lost_per_minute)}&" of margin. It pays for itself if it saves "&TEXT(IF({lost_per_minute}=0,0,D{r}/({lost_per_minute})),"0.0")&" minutes per month."'),
        ("NAT gateways: one in each zone, or only one for all", f"={c('D18')}", f"={hours('D')}*{price('NAT gateway')}+{i('nat_gb', 'D')}*{price('NAT gateway, data')}",
         lambda r: f'="With only one we save USD "&{money(f"D{r}")}&" per month. If its zone fails, the servers in the other zone lose their way out."'),
        ("Servers: pay as you go, or promise a year", f"={c('D12')}", f"={c('D12')}*(1-{g['commit']})",
         lambda r: f'="A promise for one year saves USD "&{money(f"D{r}")}&" per month. First run it for two months, then promise only what you really use."'),
        ("A test place: always on, or only 10 hours on 22 working days", f"={hours('D')}*({chosen(i('server', 'C'))}+{chosen(i('db', 'C'))})", f"=220*({chosen(i('server', 'C'))}+{chosen(i('db', 'C'))})",
         lambda r: f'="A test place that sleeps at night and on weekends costs "&TEXT(IF(B{r}=0,0,C{r}/B{r}),"0%")&" of one that never sleeps."'),
        ("CloudFront: a fixed price, or pay for every request", f"={price('CloudFront, plan Business (fixed price)')}", f"={c('D20')}",
         lambda r: f'="We have "&{money(c("D8"))}&" million requests per month"&IF({c("D8")}>125,", too many for the plan Business (125).",", the plan Business allows 125.")&" The fixed price includes a web firewall, and an attack cannot make the bill explode."'),
        ("Kubernetes: AWS runs it (EKS), or we do (k3s)", f"={hours('D')}*{price('Kubernetes control plane (EKS)')}", "=0",
         lambda r: f'="EKS costs USD "&{money(f"D{r}")}&" per month. That is "&TEXT(D{r}*{g["rate"]}/{g["person"]},"0.0")&" hours of a person. If our own Kubernetes takes more of Harish\'s time than that, EKS is cheaper."'),
    ]
    for r, (what, careful, cheap, sentence) in enumerate(rows, 5):
        put(decide, f"A{r}", what, bold=True, wrap=True), put(decide, f"B{r}", careful, USD), put(decide, f"C{r}", cheap, USD), put(decide, f"D{r}", f"=B{r}-C{r}", USD)
        put(decide, f"E{r}", sentence(r), wrap=True)
        decide.row_dimensions[r].height = 44
    after_rows = 6 + len(rows)
    put(decide, f"A{after_rows}", "Mumbai instead of us-east-1, for a normal month", bold=True, wrap=True)
    extra = lambda cell: f"INDEX(Prices!$C$5:$C${last_price},MATCH({cell},Prices!$A$5:$A${last_price},0))*(INDEX(Prices!$D$5:$D${last_price},MATCH({cell},Prices!$A$5:$A${last_price},0))-1)"
    more = "+".join(f"{quantity}*{extra(cell)}" for quantity, cell in [
        (f"{c('D7')}*{hours('D')}", i("server", "D")), (f"{i('db_copies', 'D')}*{hours('D')}", i("db", "D")), (f"{i('nat', 'D')}*{hours('D')}", '"NAT gateway"'), (i("logs", "D"), '"Logs (CloudWatch)"')])
    put(decide, f"D{after_rows}", f"={more}", USD)
    put(decide, f"E{after_rows}", f'="About USD "&{money(f"D{after_rows}")}&" per month more for the servers, the database, the ways out and the logs. In return the data stays in India, and every question that the cache cannot answer comes back about 0.2 seconds sooner."', wrap=True)
    decide.row_dimensions[after_rows].height = 44
    decide.freeze_panes = "B5"

    # ---- Start here ----
    title(start, "What does Meridian cost on AWS?", "A model for the talk with Daniel Fernandes, the CTO. Training material with list prices, not an offer.", [44, 18, 18, 4, 14, 14, 14, 14, 14, 14])
    for letter, text in zip("ABC", ("The answer", "US dollars", "Rupees")):
        put(start, f"{letter}4", text, kind="head")
    answers = [("One lab afternoon, everything switched on", f"=Cost!C{bill}", f"=B5*{g['rate']}"), ("A normal month", f"=Cost!D{bill}", f"=B6*{g['rate']}"),
               ("The Black Friday week", f"=Cost!E{bill}", f"=B7*{g['rate']}"), ("A month with a Black Friday week in it", f"=Cost!D{november}", f"=B8*{g['rate']}"),
               ("The AWS bill for one order, normal month", f"=IF({g['rate']}=0,0,C9/{g['rate']})", f"=Cost!D{after + 4}")]
    for r, (what, usd, inr) in enumerate(answers, 5):
        put(start, f"A{r}", what, bold=True), put(start, f"B{r}", usd, "0.0000" if r == 9 else USD, kind="link"), put(start, f"C{r}", inr, "0.00" if r == 9 else INR, kind="link" if r == 9 else "")
    put(start, "A11", "How to use it", kind="head"), put(start, "B11", None, kind="head"), put(start, "C11", None, kind="head")
    for r, text in enumerate(("1.  Open the sheet Inputs. Change only yellow cells.", "2.  Example: write 0% for the cache in the Black Friday week, and look at Decisions.", "3.  Every number has a source in the last column. \"A guess\" means: ask somebody.",
                              "4.  Before you show it to a client: check the prices on the pages in the sheet Prices,", "     and compare the total with the AWS Pricing Calculator (calculator.aws)."), 12):
        put(start, f"A{r}", text)
    put(start, "A18", "Colours", kind="head"), put(start, "B18", None, kind="head"), put(start, "C18", None, kind="head")
    put(start, "A19", "Yellow, blue text: you may change it", kind="input"), put(start, "A20", "Black text: calculated"), put(start, "A21", "Green text: comes from another sheet", kind="link")
    put(start, "A23", "Not in this model: tax, data between zones, e-mails, the payment provider,", kind="note"), put(start, "A24", "long backups, and the people who build new things.", kind="note")

    chart = BarChart()
    chart.type, chart.style, chart.height, chart.width, chart.gapWidth = "bar", 10, 11, 19, 45
    chart.title = "A normal month in US dollars"
    chart.add_data(Reference(cost, min_col=4, min_row=first, max_row=support), titles_from_data=False)
    chart.set_categories(Reference(cost, min_col=1, min_row=first, max_row=support))
    chart.series[0].graphicalProperties.solidFill = GREEN
    chart.dataLabels = DataLabelList(showVal=True, showSerName=False, showCatName=False, showLegendKey=False, numFmt="#,##0", dLblPos="outEnd")
    chart.legend, chart.roundedCorners, chart.title.overlay = None, False, False
    chart.x_axis.delete, chart.x_axis.scaling.orientation = False, "maxMin"
    chart.y_axis.delete, chart.y_axis.majorGridlines = True, None                   # every bar has its number, so nobody needs the axis
    start.add_chart(chart, "E4")

    for ws in wb:
        ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.sheet_properties.tabColor = GREEN if ws is not inputs else ORANGE
    wb.calculation.fullCalcOnLoad = True
    wb.properties.title, wb.properties.creator = "Meridian: cost on AWS", "FDE program"
    return wb


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("meridian-cost-model.xlsx")
    build().save(target)
    print(f"{target.name}: open it with Excel, LibreOffice or Google Sheets")
