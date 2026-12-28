# shellcheck shell=bash
# The first lines of every script in this kit:   source "$(dirname "$(readlink -f "$0")")/lib.sh"
#
# -e  stop at the first command that fails            -u  a variable that nobody set is an error, not an empty text
# -E  the ERR trap below also works inside functions  pipefail  "a | b" fails when a fails, not only when b fails
set -Eeuo pipefail
umask 077                       # new files are readable only by their owner
export LC_ALL=C                 # numbers and sorting are the same on every computer

log()  { printf '%s %-5s %s\n' "$(date -u +%FT%TZ)" "$1" "${*:2}" >&2; }   # to stderr, so stdout stays clean for data
info() { log INFO "$@"; }
warn() { log WARN "$@"; }
die()  { log ERROR "$@"; exit 1; }

# shellcheck disable=SC2154  # "code" gets its value inside the trap
trap 'code=$?; log ERROR "line $LINENO of ${BASH_SOURCE[0]##*/}: \"$BASH_COMMAND\" ended with code $code$( ((code != 141)) || echo " (the reader of its output stopped early)")"; exit "$code"' ERR

first() { awk -v n="$1" 'NR <= n'; }     # "| head -5" stops reading early. That kills the program before it, and with pipefail our script as well.

need() {                        # need curl sqlite3     stops with a clear text when a program is missing
  local tool
  for tool in "$@"; do command -v "$tool" >/dev/null || die "Please install \"$tool\" first."; done
}

only_root() { [[ $EUID -eq 0 ]] || die "This needs administrator rights. Run it again with sudo."; }

one_at_a_time() {               # a slow backup must not meet the next backup
  local lock=${LOCK_DIR:-/run/lock}/$1.lock
  exec 9>"$lock"
  flock -n 9 || die "$1 is already running."
}

retry() {                       # retry 5 command ...     waits 1, 2, 4, 8 seconds between the tries
  local tries=$1 wait=1 n
  shift
  for ((n = 1; ; n++)); do
    "$@" && return 0
    ((n < tries)) || { warn "gave up after $tries tries: $*"; return 1; }
    sleep "$wait"
    wait=$((wait * 2))
  done
}
