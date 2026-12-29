#!/usr/bin/env bash
# The Linux gym: 24 small tasks on a copy of a messy server. It works on every Linux, also in AWS CloudShell. No administrator rights needed.
#
#   ./gym.sh start          make the practice folder (~/linux-gym, or the folder in GYM)
#   ./gym.sh show [N]       show the next task, or task N          ./gym.sh check [N]   did it work?
#   ./gym.sh hint [N]       a hint                                 ./gym.sh solution N  one way to do it
#   ./gym.sh progress       what is done                           ./gym.sh reset       delete the practice folder and all its programs
set -uo pipefail
here=$(dirname "$(readlink -f "$0")")
gym=${GYM:-$HOME/linux-gym}
declare -A LEVEL TITLE TEXT HINT SOLUTION
# shellcheck source=linux-gym/tasks.sh
source "$here/tasks.sh"
total=${#TITLE[@]}

die() { echo "$*" >&2; exit 1; }
stop_programs() { pkill -9 -f '^(cruncher|stubborn)' 2>/dev/null; pkill -f 'http.server 9417' 2>/dev/null; true; }
next() { local n; for ((n = 1; n <= total; n++)); do grep -qx "$n" .done || { echo "$n"; return; }; done; echo 0; }

command=${1:-}
if [[ $command == start ]]; then
  [[ ! -e $gym ]] || die "The folder $gym exists already. To begin again: $0 reset"
  for tool in python3 awk find sed; do command -v "$tool" >/dev/null || die "Please install \"$tool\" first."; done
  mkdir -p "$gym"
  python3 -B "$here/world.py" "$gym" || die "Building the folder failed."
  cd "$gym" || exit 1
  touch .done
  echo "linux-gym" >.marker
  sha256sum <server/srv/tools/start-shop.sh >.start-shop.sum
  echo "Your practice folder is ready. Go there now:   cd $gym"
  echo "Then type:                                     $here/gym.sh show"
  exit
fi
[[ -n $command ]] || { sed -n '2,/^set/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
[[ -f $gym/.marker ]] || die "There is no practice folder yet. First: $0 start"
cd "$gym" || exit 1
n=${2:-$(next)}
[[ $command =~ ^(progress|reset)$ || $n =~ ^[0-9]+$ ]] || die "Which task? A number from 1 to $total."
[[ $command =~ ^(progress|reset)$ || $n -le $total ]] || die "There are only $total tasks."
if [[ $command =~ ^(show|check|hint)$ && $n -eq 0 ]]; then echo "All $total tasks are done. Congratulations!"; exit; fi

case $command in
  show)
    level=$(for ((i = n; i > 0; i--)); do [[ -n ${LEVEL[$i]:-} ]] && { echo "${LEVEL[$i]}"; break; }; done)
    printf '\n%s\nTask %s of %s: %s\n\n' "$level" "$n" "$total" "${TITLE[$n]}"
    fold -s -w 100 <<<"${TEXT[$n]}"
    printf '\nYou work in %s.   When you are ready: gym.sh check\n' "$gym"
    if declare -F "setup_$n" >/dev/null && ! grep -qx "$n" .done && "check_$n" >/dev/null 2>&1; then "setup_$n"; elif [[ $n == 17 ]]; then setup_17; fi ;;
  check)
    if reason=$("check_$n"); then
      grep -qx "$n" .done || echo "$n" >>.done
      echo "Right! Task $n is done ($(sort -u .done | wc -l) of $total). Next: gym.sh show"
    else echo "Not yet. $reason"; exit 1; fi ;;
  hint) fold -s -w 100 <<<"${HINT[$n]}" ;;
  solution) echo "${SOLUTION[$n]}" ;;
  progress)
    for ((i = 1; i <= total; i++)); do
      [[ -z ${LEVEL[$i]:-} ]] || printf '\n%s\n' "${LEVEL[$i]}"
      if grep -qx "$i" .done; then printf '  [x] %2d  %s\n' "$i" "${TITLE[$i]}"; else printf '  [ ] %2d  %s\n' "$i" "${TITLE[$i]}"; fi
    done ;;
  reset) stop_programs; cd / && rm -rf "$gym"; echo "Removed $gym" ;;
  *) die "I do not know \"$command\". Start without a word to see the help." ;;
esac
