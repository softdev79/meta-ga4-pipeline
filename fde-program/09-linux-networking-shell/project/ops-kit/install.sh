#!/usr/bin/env bash
# Install the kit on a server: the scripts go to /opt/meridian-ops, the timers start.
#
#   sudo BACKUP_DB=/srv/shop/shop.db HEALTH_OPTIONS="--url http://127.0.0.1:8000/readyz" ./install.sh
#
# Optional: BACKUP_OPTIONS="--s3 s3://my-bucket/shop"     ALERT_TOPIC=arn:aws:sns:...
source "$(dirname "$(readlink -f "$0")")/lib.sh"
only_root
need install systemctl sqlite3 curl flock
here=$(dirname "$(readlink -f "$0")")
: "${BACKUP_DB:?Which database? Example: BACKUP_DB=/srv/shop/shop.db}"

id -u meridian >/dev/null 2>&1 || useradd --system --home-dir /var/lib/meridian --shell /usr/sbin/nologin meridian    # an account that nobody can log in with
install -d -m 755 /opt/meridian-ops
install -m 755 "$here"/*.sh /opt/meridian-ops/
install -d -m 750 -o meridian -g meridian /var/backups/meridian
install -m 640 -g meridian /dev/stdin /etc/meridian-ops.env <<END
BACKUP_DB=$BACKUP_DB
BACKUP_OPTIONS=${BACKUP_OPTIONS:-}
HEALTH_OPTIONS=${HEALTH_OPTIONS:-} --backups /var/backups/meridian
ALERT_TOPIC=${ALERT_TOPIC:-}
AWS_REGION=${AWS_REGION:-us-east-1}
END
install -m 644 "$here"/units/* /etc/systemd/system/
systemctl daemon-reload
systemctl start meridian-backup.service          # the first backup now, so the health check has something to find
systemctl enable --now meridian-backup.timer meridian-health.timer
systemctl list-timers 'meridian-*' --no-pager
