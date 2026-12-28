#!/usr/bin/env bash
# Is everything all right? One line per check. systemd starts this every 5 minutes (units/meridian-health.timer).
#
#   ./health.sh [--url http://127.0.0.1:8000/readyz]... [--disk 85] [--memory 90] [--cert shop.example.com:443] [--backups /var/backups/meridian]
#
# Exit code 1 when something is wrong. Then systemd starts meridian-alert@.service.
source "$(dirname "$(readlink -f "$0")")/lib.sh"
trap - ERR                      # here a failing command is a result, not an accident

urls=() disk=85 memory=90 certs=() backups="" bad=0
while (($#)); do
  case $1 in
    --url) urls+=("$2") ;;
    --disk) disk=$2 ;;
    --memory) memory=$2 ;;
    --cert) certs+=("$2") ;;
    --backups) backups=$2 ;;
    *) die "I do not know the option $1. See the first lines of this file." ;;
  esac
  shift 2
done
say() { printf '%-5s %-9s %s\n' "$@"; [[ $1 == ok ]] || bad=1; }      # say ok|BAD WHAT TEXT

for url in "${urls[@]}"; do
  read -r code seconds < <(curl -s -m 10 -o /dev/null -w '%{http_code} %{time_total}\n' "$url" || true)
  if [[ $code == 200 ]]; then say ok url "$url answered in $seconds s"; else say BAD url "$url answered with ${code/000/nothing}"; fi
done
while read -r used place; do
  used=${used%\%}
  if ((used < disk)); then say ok disk "$place is $used% full"; else say BAD disk "$place is $used% full. Biggest folders: $(du -x -d2 "$place" 2>/dev/null | sort -rn | sed -n '2,4p' | cut -f2 | paste -sd' ')"; fi
done < <(df --output=pcent,target -x tmpfs -x devtmpfs -x overlay -x squashfs -x efivarfs 2>/dev/null | tail -n +2)
used=$(awk '/^MemTotal/ { t = $2 } /^MemAvailable/ { a = $2 } END { printf "%d", (t - a) * 100 / t }' /proc/meminfo)
if ((used < memory)); then say ok memory "$used% in use"; else say BAD memory "$used% in use. Biggest: $(ps -eo comm --sort=-rss | sed -n '2,4p' | paste -sd' ')"; fi
for host in "${certs[@]}"; do
  end=$(openssl s_client -connect "$host" -servername "${host%:*}" </dev/null 2>/dev/null | openssl x509 -noout -enddate 2>/dev/null | cut -d= -f2)
  if [[ -z $end ]]; then say BAD cert "$host shows no certificate"; continue; fi
  days=$((($(date -d "$end" +%s) - $(date +%s)) / 86400))
  if ((days > 14)); then say ok cert "$host is valid for $days more days"; else say BAD cert "$host ends in $days days"; fi
done
if [[ -n $backups ]]; then
  newest=$(find "$backups" -maxdepth 1 -name 'backup-*.gz' -mmin -1560 2>/dev/null | sort | tail -n 1)      # 26 hours
  if [[ -n $newest ]]; then say ok backup "${newest##*/}"; else say BAD backup "no backup in the last 26 hours"; fi
fi
exit "$bad"
