"""Bring the database of Module 11 back to a moment in the past, and measure how long that takes. Nothing is overwritten.

    python restore_drill.py plan                      what can be brought back, and until when? Changes nothing
    python restore_drill.py run --minutes-ago 15      make a second database from that moment, next to the real one
    python restore_drill.py status                    how far is it?
    python restore_drill.py clean                     delete the second database again (only that one)

The second database costs the same as the first one, about USD 0.02 per hour. Always end with "clean".
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import boto3
from botocore.exceptions import ClientError

SOURCE = "meridian-live"
COPY = "meridian-restore-drill"                       # "clean" deletes only what has exactly this name
NOTES = Path("runs") / "restore-drill.json"


def find(rds, name: str) -> dict | None:
    try:
        return rds.describe_db_instances(DBInstanceIdentifier=name)["DBInstances"][0]
    except ClientError as error:
        if error.response["Error"]["Code"] == "DBInstanceNotFound":
            return None
        raise


def ago(moment: datetime) -> str:
    minutes = (datetime.now(UTC) - moment).total_seconds() / 60
    return f"{minutes:.0f} minutes ago" if minutes < 120 else f"{minutes / 60:.0f} hours ago"


def plan(rds) -> None:
    db = find(rds, SOURCE) or sys.exit(f"There is no database {SOURCE}. First: terraform apply in 11-aws-terraform/project/live")
    print(f"{SOURCE}: {db['DBInstanceClass']}, {db['AllocatedStorage']} GB, {'a second copy in another building' if db['MultiAZ'] else 'ONE copy. If its building fails, we wait or we restore'}")
    if not db["BackupRetentionPeriod"]:
        sys.exit("Backups are switched OFF. Nothing can be brought back.")
    last = db.get("LatestRestorableTime")
    print(f"Backups are kept for {db['BackupRetentionPeriod']} day(s). Any second can be brought back" + (f" until {last:%H:%M:%S} UTC ({ago(last)})." if last else "."))
    print("So we would lose the last few minutes (that is our RPO). How long it takes until the shop runs again (our RTO) nobody knows before somebody has tried it:  python restore_drill.py run")


def run(rds, minutes: float) -> None:
    db = find(rds, SOURCE) or sys.exit(f"There is no database {SOURCE}.")
    if find(rds, COPY):
        sys.exit(f"{COPY} exists already. First: python restore_drill.py clean")
    moment = datetime.now(UTC) - timedelta(minutes=minutes)
    last = db.get("LatestRestorableTime")
    if last and moment > last:
        sys.exit(f"The newest moment that can be brought back is {last:%H:%M:%S} UTC ({ago(last)}). Take --minutes-ago {(datetime.now(UTC) - last).total_seconds() / 60 + 1:.0f}")
    print(f"A new database {COPY} with everything that was true at {moment:%Y-%m-%d %H:%M:%S} UTC. {SOURCE} keeps running and is not touched.")
    start = time.time()
    rds.restore_db_instance_to_point_in_time(
        SourceDBInstanceIdentifier=SOURCE, TargetDBInstanceIdentifier=COPY, RestoreTime=moment, DBInstanceClass=db["DBInstanceClass"],
        DBSubnetGroupName=db["DBSubnetGroup"]["DBSubnetGroupName"], VpcSecurityGroupIds=[g["VpcSecurityGroupId"] for g in db["VpcSecurityGroups"]],      # without this line the copy gets the default group, and nobody reaches it
        MultiAZ=False, PubliclyAccessible=False, DeletionProtection=False, CopyTagsToSnapshot=False,
        Tags=[{"Key": "Project", "Value": "fde-program"}, {"Key": "Lab", "Value": "m12-restore-drill"}])
    NOTES.parent.mkdir(exist_ok=True)
    NOTES.write_text(json.dumps({"start": start, "moment": moment.isoformat()}))
    seen = ""
    while (state := (find(rds, COPY) or {}).get("DBInstanceStatus", "?")) != "available":
        if state != seen:
            print(f"  {(time.time() - start) / 60:5.1f} min   {state}")
            seen = state
        time.sleep(15)
    status(rds)


def status(rds) -> None:
    copy = find(rds, COPY)
    if not copy:
        sys.exit(f"There is no {COPY}. Start one with: python restore_drill.py run --minutes-ago 15")
    print(f"{COPY} is {copy['DBInstanceStatus']}.")
    if copy["DBInstanceStatus"] == "available":
        notes = json.loads(NOTES.read_text()) if NOTES.exists() else None
        if notes:
            notes.setdefault("minutes", round((time.time() - notes["start"]) / 60, 1))
            NOTES.write_text(json.dumps(notes))
            print(f"It took {notes['minutes']} minutes until it answered. Write that number into the plan.")
        address = copy["Endpoint"]["Address"]
        print(f"""
Now look into both, on the server (terraform output -raw open_a_shell). The program inside the cluster may talk to the new one, because it has the same security group:

  sudo k3s kubectl -n meridian exec deploy/api -- python -c "
  import os, sqlalchemy as s
  url = s.engine.make_url(os.environ['MERIDIAN_DATABASE_URL'])
  for host in (url.host, '{address}'):
      with s.create_engine(url.set(host=host)).connect() as c:
          print(host.split('.')[0], *c.execute(s.text('select count(*), max(created_at) from orders')).one())"

If this were real, the shop would now move to the new one: write its address into the parameter /meridian/live/database-host and run ./release.sh again (Module 11).
When you have seen enough:  python restore_drill.py clean""")


def clean(rds) -> None:
    if not find(rds, COPY):
        print("Nothing to clean.")
        return
    rds.delete_db_instance(DBInstanceIdentifier=COPY, SkipFinalSnapshot=True, DeleteAutomatedBackups=True)
    print(f"{COPY} is being deleted, that takes some minutes. {SOURCE} was not touched.")


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=["plan", "run", "status", "clean"])
    p.add_argument("--minutes-ago", type=float, default=15)
    p.add_argument("--region", default="us-east-1")
    a = p.parse_args()
    rds = boto3.client("rds", region_name=a.region)
    {"plan": plan, "run": lambda r: run(r, a.minutes_ago), "status": status, "clean": clean}[a.what](rds)


if __name__ == "__main__":
    main()
