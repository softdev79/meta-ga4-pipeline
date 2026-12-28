"""Builds the practice folder of the Linux gym: a small copy of a messy server. Always the same content."""
import json
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_logs import lines  # noqa: E402  (the folder above has to be known first)


def build(root: Path) -> None:
    rng = random.Random(24)
    server = root / "server"
    for folder in ("etc/shop", "etc/nginx", "var/log", "srv/exports", "srv/tools", "srv/team", "srv/photos/2025", "home/arjun"):
        (server / folder).mkdir(parents=True)
    for folder in ("answers", "my", "backup"):
        (root / folder).mkdir()

    (server / "var/log/access.log").write_text("\n".join(lines()) + "\n")
    with open(server / "var/log/app.log", "w") as f:
        for n in range(3000):
            f.write(json.dumps({"level": rng.choices(["info", "warning", "error"], [90, 8, 2])[0], "path": rng.choice(["/api/orders", "/api/stock", "/api/ops/kpis"]),
                                "ms": 48_213 if n == 1877 else round(rng.lognormvariate(4, 0.9)), "trace_id": f"{rng.getrandbits(48):012x}"}) + "\n")
    with open(server / "srv/orders.csv", "w") as f:
        f.write("order_id,warehouse,amount_rupees,status\n")
        for n in range(5000):
            f.write(f"{100_000 + n},{rng.choices(['BLR', 'BHI', 'GGN'], [45, 32, 23])[0]},{rng.randint(1, 90) * 50 - 1},{rng.choice(['paid', 'shipped', 'delivered'])}\n")

    app = "DB_HOST=old-db.meridian.internal\nDB_PORT=5432\nPORT=eight thousand\nDATA_DIR=server/srv/missing\nWORKERS=2\n"
    (server / "etc/shop/app.conf").write_text(app)
    (server / "etc/shop/app.conf.bak").write_text(app.replace("WORKERS=2", "WORKERS=1").replace("eight thousand", "8000"))
    (server / "etc/shop/reports.conf").write_text("SOURCE=old-db.meridian.internal\nREPLICA=old-db.meridian.internal:5433\nFORMAT=pdf\n")
    (server / "etc/nginx/shop.conf").write_text("server {\n  listen 80;\n  location / { proxy_pass http://127.0.0.1:8000; }\n  # database: old-db.meridian.internal\n}\n")
    (server / "etc/shop/secret.env").write_text("DB_PASSWORD=change-me\n")
    os.chmod(server / "etc/shop/secret.env", 0o644)

    for day in range(1, 15):
        file = server / f"srv/exports/orders-2026-11-{day:02d}.csv"
        file.write_text("order_id,amount\n" + "".join(f"{day}{n:04d},{rng.randint(1, 9000)}\n" for n in range(40)))
        os.utime(file, (1_793_500_000 + day * 86_400,) * 2)
    (server / "srv/photos/2025/old camera backup.raw").write_bytes(bytes(6_000_000))
    (server / "home/arjun/notes.txt").write_text("Ask the vendor about the printer in Bhiwandi.\n")
    for name in ("srv/photos/2025/list.txt", "home/arjun/shared list.txt", "etc/nginx/mime.types"):
        (server / name).touch()
        os.chmod(server / name, 0o666)
    os.chmod(server / "srv/team", 0o755)

    tools = server / "srv/tools"
    (tools / "report.sh").write_text('#!/usr/bin/env bash\necho "report for $(date +%F)"\n')
    os.chmod(tools / "report.sh", 0o644)
    (tools / "noisy.sh").write_text('#!/usr/bin/env bash\necho "12 parcels packed"\necho "printer 3 has no paper" >&2\necho "9 parcels shipped"\n')
    (tools / "start-shop.sh").write_text('''#!/usr/bin/env bash
# Starts the shop. Do not change this script: the settings are in server/etc/shop/app.conf
set -u
source server/etc/shop/app.conf 2>/dev/null
[[ $PORT =~ ^[0-9]+$ ]] || { echo "start-shop: PORT must be a number, but it is \\"$PORT\\"" >&2; exit 1; }
[[ -d $DATA_DIR ]] || { echo "start-shop: there is no folder $DATA_DIR" >&2; exit 1; }
echo "shop started on port $PORT with data in $DATA_DIR"
''')
    for name in ("noisy.sh", "start-shop.sh"):
        os.chmod(tools / name, 0o755)
    (root / "my/collect.sh").write_text('''#!/usr/bin/env bash
# Copies all .txt files below a folder into another folder, and prints how many it copied.   collect.sh FROM TO
from=$1
to=$2
mkdir $to
for file in $(find $from -name *.txt); do
  cp $file $to
done
ls $to | wc -l
''')
    os.chmod(root / "my/collect.sh", 0o755)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
