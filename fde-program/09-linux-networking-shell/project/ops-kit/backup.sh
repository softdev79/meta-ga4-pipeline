#!/usr/bin/env bash
# Back up a database, and prove at once that the backup can be restored.
#
#   ./backup.sh run  --db shop.db --to /var/backups/meridian [--keep 7] [--s3 s3://my-bucket/backups]
#   ./backup.sh run  --db postgresql://user@host/shop --to ...        (password in ~/.pgpass, never on the command line)
#   ./backup.sh list --to /var/backups/meridian
#   ./backup.sh restore FILE --db new-shop.db                         refuses to overwrite an existing database
source "$(dirname "$(readlink -f "$0")")/lib.sh"

command=${1:-} db="" to="" keep=7 s3="" file=""
shift || true
[[ $command == restore ]] && { file=${1:-}; shift || true; }
while (($#)); do
  case $1 in
    --db) db=$2; shift 2 ;;
    --to) to=$2; shift 2 ;;
    --keep) keep=$2; shift 2 ;;
    --s3) s3=${2%/}; shift 2 ;;
    *) die "I do not know the option $1. See the first lines of this file." ;;
  esac
done

rows() {                        # rows DATABASE   the number of rows in every table, one table per line
  if [[ $1 == postgresql://* ]]; then
    psql -qAt "$1" -c "SELECT format('SELECT %L, count(*) FROM %I;', tablename, tablename) FROM pg_tables WHERE schemaname = 'public' ORDER BY 1" | psql -qAt -F' ' "$1"
  else
    sqlite3 "$1" "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name" |
      while IFS= read -r t; do echo "$t $(sqlite3 "$1" "SELECT count(*) FROM \"$t\"")"; done
  fi
}

run() {
  [[ -n $db && -n $to ]] || die "Needed: --db and --to"
  need gzip sha256sum flock
  [[ $keep =~ ^[1-9][0-9]*$ ]] || die "--keep needs a number from 1"
  mkdir -p "$to"
  LOCK_DIR=$to one_at_a_time backup
  work=$(mktemp -d "$to/.work-XXXXXX")
  trap 'rm -rf "$work"' EXIT                    # also after an error: never leave half a backup behind
  local name before after
  name="backup-$(date -u +%Y%m%dT%H%M%SZ)"

  if [[ $db == postgresql://* ]]; then
    need pg_dump psql
    pg_dump --format=plain --no-owner "$db" | gzip >"$work/$name.sql.gz"
    name+=.sql.gz
    gzip -t "$work/$name"
    [[ $(zcat "$work/$name" | tail -n 20) == *"PostgreSQL database dump complete"* ]] || die "The dump is not complete."
    # A full test needs an empty database. TEST_DB=postgresql://.../restore_test
    if [[ -n ${TEST_DB:-} ]]; then
      psql -q "$TEST_DB" -c 'DROP SCHEMA public CASCADE; CREATE SCHEMA public' 2>/dev/null
      zcat "$work/$name" | psql -q -v ON_ERROR_STOP=1 "$TEST_DB" >/dev/null
      after=$(rows "$TEST_DB")
    else warn "TEST_DB is not set, so I checked only that the file is complete"; after=""; fi
  else
    need sqlite3
    [[ -f $db ]] || die "There is no database $db"
    sqlite3 "$db" ".timeout 10000" ".backup '$work/copy.db'"      # a plain cp could catch the database in the middle of a change
    [[ $(sqlite3 "$work/copy.db" 'PRAGMA integrity_check') == ok ]] || die "The copy is damaged."
    before=$(rows "$work/copy.db")
    gzip <"$work/copy.db" >"$work/$name.db.gz"
    name+=.db.gz
    gunzip <"$work/$name" >"$work/restored.db"                     # the proof: unpack it and count
    after=$(rows "$work/restored.db")
    [[ $before == "$after" ]] || die "The restored copy is different. This backup is not worth anything."
  fi
  (cd "$work" && sha256sum "$name" >"$name.sha256")
  mv "$work/$name.sha256" "$work/$name" "$to/"                    # the file gets its final name only now, when it is good
  if [[ -n $s3 ]]; then
    need aws
    retry 3 aws s3 cp --only-show-errors "$to/$name" "$s3/$name"
    retry 3 aws s3 cp --only-show-errors "$to/$name.sha256" "$s3/$name.sha256"
  fi
  info "wrote and tested $to/$name ($(du -h "$to/$name" | cut -f1), $(awk '{ n += $NF } END { print n + 0 }' <<<"$after") rows)"

  # Delete old ones last: when today's backup failed, we never come here, and the old ones stay.
  find "$to" -maxdepth 1 -name 'backup-*.gz' | sort -r | tail -n +$((keep + 1)) | while IFS= read -r old; do
    rm -f "$old" "$old.sha256"
    info "deleted $old (we keep $keep)"
  done
}

list() {
  [[ -n $to ]] || die "Needed: --to"
  local f state
  printf '%-10s %8s  %s\n' state size file
  find "$to" -maxdepth 1 -name 'backup-*.gz' | sort | while IFS= read -r f; do
    if (cd "$to" && sha256sum -c "${f##*/}.sha256" >/dev/null 2>&1); then state=good; else state=DAMAGED; fi
    printf '%-10s %8s  %s\n' "$state" "$(du -h "$f" | cut -f1)" "$f"
  done
}

restore() {
  [[ -f $file && -n $db ]] || die "Needed: restore FILE --db TARGET"
  (cd "$(dirname "$file")" && sha256sum -c "$(basename "$file").sha256" >/dev/null 2>&1) || die "$file is damaged. Take another one."
  if [[ $db == postgresql://* ]]; then
    [[ $(psql -qAt "$db" -c "SELECT count(*) FROM pg_tables WHERE schemaname = 'public'") == 0 ]] || die "$db is not empty."
    zcat "$file" | psql -q -v ON_ERROR_STOP=1 "$db" >/dev/null
  else
    [[ ! -e $db ]] || die "$db exists already. Restore to a new name, look at it, and then change the names."
    gunzip <"$file" >"$db"
  fi
  rows "$db"
}

case $command in
  run | list | restore) "$command" ;;
  *) sed -n '2,/^source/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2 ;;
esac
