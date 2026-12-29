#!/bin/sh
# Every database server of this lab starts here. If its disk is empty, there are three ways to fill it.
set -e
if [ ! -s "$PGDATA/PG_VERSION" ]; then
  mkdir -p "$PGDATA" && chown postgres "$PGDATA" && chmod 700 "$PGDATA"
  if [ -n "$COPY_FROM" ]; then                                   # 1. a copy of the other server, which then follows it for ever
    until pg_isready -q -h "$COPY_FROM"; do sleep 0.3; done
    gosu postgres pg_basebackup -R -X stream -c fast -D "$PGDATA" -d "host=$COPY_FROM user=meridian application_name=$ME"
  elif [ -n "$RESTORE_UNTIL" ]; then                             # 2. last night's backup, then the diary (WAL) up to one moment
    cp -a /archive/base/. "$PGDATA"
    { echo "restore_command = 'cp /archive/%f %p'"; echo "recovery_target_time = '$RESTORE_UNTIL'"; echo "recovery_target_action = 'promote'"; } >> "$PGDATA/postgresql.auto.conf"
    touch "$PGDATA/recovery.signal" && chown -R postgres "$PGDATA"
  fi                                                             # 3. a new, empty database: the normal start of the image does that
fi
chown postgres /archive
# who may come in, and how. From outside only with a password. "all" does not include copying the whole database, that needs its own lines
printf '%s\n' 'local all,replication all trust' 'host all all all scram-sha-256' 'host replication all all scram-sha-256' > /etc/who-may-come-in.conf
[ "$ME" = restored ] && archive=off || archive=on
# wal = the diary. The database first writes every change there. A copy reads the diary of the other server.
# archive: finished pages of the diary go to a safe place. On AWS that is S3, and RDS does it for you.
exec docker-entrypoint.sh postgres -c wal_level=replica -c max_wal_senders=5 -c wal_keep_size=256MB -c hot_standby=on -c max_connections=40 -c shared_buffers=32MB \
  -c "archive_mode=$archive" -c "archive_command=test -f /archive/%f || cp %p /archive/%f" -c archive_timeout=20 -c wal_sender_timeout=5s -c wal_receiver_timeout=5s -c wal_retrieve_retry_interval=500ms \
  -c "log_line_prefix=%m " -c hba_file=/etc/who-may-come-in.conf -c log_statement=mod -c log_timezone=UTC -c timezone=UTC
