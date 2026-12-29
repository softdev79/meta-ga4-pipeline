#!/usr/bin/env bash
# Meridian's network on your own computer. Every "computer" is a network namespace: it has its own addresses, routes and firewall.
#
#   sudo ./netlab.sh up              build it                     sudo ./netlab.sh down        remove everything
#   sudo ./netlab.sh test            who can reach whom?          sudo ./netlab.sh map         the picture
#   sudo ./netlab.sh shell web       work on the computer "web"   sudo ./netlab.sh look web    its addresses, routes, open ports
#   sudo ./netlab.sh break 3         something is broken now (1 to 8). Find it!
#   sudo ./netlab.sh hint 3          where to look                sudo ./netlab.sh answer 3    what it was
set -Eeuo pipefail
here=$(dirname "$(readlink -f "$0")")
run=/run/netlab
all=(internet visitor edge web db office legacy)

die() { echo "$*" >&2; exit 1; }
on()  { ip netns exec "ml-$1" "${@:2}"; }            # on web ip route      runs a command on that computer
serve() {                                            # serve web shop 0.0.0.0     starts a program on that computer
  local host=$1 name=$1-$2
  if [[ -f $run/$name.pid ]]; then kill "$(<"$run/$name.pid")" 2>/dev/null || true; sleep 0.2; fi
  ip netns exec "ml-$host" python3 "$here/servers.py" "${@:2}" >"$run/$name.log" 2>&1 &
  echo $! >"$run/$name.pid"
}
cable() {                                            # cable web 10.20.1.10/24 edge 10.20.1.1/24 NAME      a cable between two computers
  ip link add "$5" netns "ml-$1" type veth peer name "$5" netns "ml-$3"
  ip -n "ml-$1" addr add "$2" dev "$5"; ip -n "ml-$1" link set "$5" up
  ip -n "ml-$3" addr add "$4" dev "$5"; ip -n "ml-$3" link set "$5" up
}

up() {
  if ip netns list | grep '^ml-' >/dev/null; then die "It is already running. First: $0 down"; fi
  trap 'echo "Building the network failed. Clean up with: $0 down" >&2' ERR
  mkdir -p "$run"
  local c
  for c in "${all[@]}"; do ip netns add "ml-$c"; ip -n "ml-$c" link set lo up; done
  cable visitor 198.51.100.10/24 internet 198.51.100.1/24 home
  cable edge    203.0.113.10/30  internet 203.0.113.9/30  cloud
  cable office  203.0.113.20/30  internet 203.0.113.21/30 pune
  cable web     10.20.1.10/24    edge     10.20.1.1/24    public
  cable db      10.20.2.10/24    edge     10.20.2.1/24    private
  cable legacy  192.168.10.5/24  office   192.168.10.1/24 lan
  ip -n ml-visitor route add default via 198.51.100.1
  ip -n ml-edge    route add default via 203.0.113.9
  ip -n ml-office  route add default via 203.0.113.21
  ip -n ml-web     route add default via 10.20.1.1
  ip -n ml-db      route add default via 10.20.2.1
  ip -n ml-legacy  route add default via 192.168.10.1
  ip -n ml-internet addr add 192.0.2.80/32 dev lo      # a website somewhere: updates.example
  ip -n ml-internet addr add 192.0.2.53/32 dev lo      # a public name server
  ip -n ml-edge     addr add 10.20.0.2/32 dev lo       # the name server inside the cloud network, as in a real VPC
  for c in internet edge office; do on "$c" sysctl -qw net.ipv4.ip_forward=1; done      # only these three pass on packets of others

  on edge nft -f - <<'END'
table ip nat {
  chain in  { type nat hook prerouting priority dstnat;  iifname "cloud" tcp dport 80 dnat to 10.20.1.10:8000; }
  chain out { type nat hook postrouting priority srcnat; oifname "cloud" masquerade; }
}
table inet filter {
  chain forward {
    type filter hook forward priority filter; policy drop;
    ct state established,related accept
    iifname "cloud" ip daddr 10.20.1.10 tcp dport 8000 accept
    iifname { "public", "private" } accept
  }
}
END
  on db nft -f - <<'END'
table inet filter {
  chain input {
    type filter hook input priority filter; policy drop;
    iifname "lo" accept
    ct state established,related accept
    icmp type echo-request accept
    ip saddr 10.20.1.0/24 tcp dport 5432 accept
  }
}
END
  on office nft -f - <<'END'
table ip nat {
  chain out { type nat hook postrouting priority srcnat; oifname "pune" masquerade; }
}
table inet filter {
  chain forward {
    type filter hook forward priority filter; policy drop;
    ct state established,related accept
    iifname "lan" accept
  }
}
END
  echo '{"shop.meridian.example": "203.0.113.10", "updates.example": "192.0.2.80"}' >"$run/public.json"
  echo '{"db.meridian.internal": "10.20.2.10", "web.meridian.internal": "10.20.1.10", "shop.meridian.example": "203.0.113.10", "updates.example": "192.0.2.80"}' >"$run/internal.json"
  for c in "${all[@]}"; do mkdir -p "/etc/netns/ml-$c"; echo "nameserver 192.0.2.53" >"/etc/netns/ml-$c/resolv.conf"; done
  for c in web db; do echo "nameserver 10.20.0.2" >"/etc/netns/ml-$c/resolv.conf"; done
  serve internet dns 192.0.2.53 "$run/public.json"
  serve edge     dns 10.20.0.2 "$run/internal.json"
  serve web      shop 0.0.0.0
  serve db       tcp 5432 "12000 orders"
  serve legacy   tcp 1433 "MRDSQL01"
  serve internet tcp 80 "security updates"
  sleep 0.7
  echo "The network is up. Next: $0 test"
}

down() {
  local f c
  for f in "$run"/*.pid; do [[ -f $f ]] && kill "$(<"$f")" 2>/dev/null || true; done
  for c in "${all[@]}"; do ip netns del "ml-$c" 2>/dev/null || true; rm -rf "/etc/netns/ml-$c"; done
  rm -rf "$run"
  echo "Everything is removed."
}

talk() { on "$1" timeout 2 bash -c "exec 3<>/dev/tcp/$2/$3 && head -n 1 <&3" 2>/dev/null; }      # the first line that a server says
web()  { on "$1" curl -s -m 2.5 "http://$2" 2>/dev/null; }

want=() text=()
expect() {                                           # expect yes|no "what we try" command ...     all tries run at the same time
  local n=${#want[@]}
  want+=("$1"); text+=("$2")
  { "${@:3}" || true; } >"$run/try-$n" &
}
check() {
  local n got problems=0
  rm -f "$run"/try-*
  expect yes "a visitor opens http://shop.meridian.example"                 web visitor shop.meridian.example
  expect yes "a visitor opens the big page /catalogue"                      web visitor shop.meridian.example/catalogue
  expect yes "the shop reaches its database (web -> db:5432)"               talk web db.meridian.internal 5432
  expect yes "the database server can load updates (db -> updates.example)" talk db updates.example 80
  expect yes "the old server in Pune can call the shop (outgoing)"          web legacy shop.meridian.example
  expect no  "a visitor reaches the database directly"                      talk visitor 10.20.2.10 5432
  expect no  "somebody on the internet reaches the old SQL Server"          talk internet 192.168.10.5 1433
  expect no  "the shop reaches the old SQL Server"                          talk web 192.168.10.5 1433
  wait
  echo "     works?"
  for n in "${!want[@]}"; do
    got=no
    if grep -qE 'open\. The database says|orders$|MRDSQL01|updates' "$run/try-$n"; then got=yes; fi
    if [[ $got == "${want[$n]}" ]]; then printf 'ok   %-3s  %s\n' "$got" "${text[$n]}"
    else printf 'BAD  %-3s  %s   (should be: %s)\n' "$got" "${text[$n]}" "${want[$n]}"; problems=$((problems + 1)); fi
  done
  printf '\n%s problems\n' "$problems"
  return "$problems"
}

look() {
  echo "--- addresses"; ip -n "ml-$1" -br -4 addr
  echo "--- routes";    ip -n "ml-$1" route
  echo "--- programs that listen"; on "$1" ss -tulnH | awk '{ print $1, $5 }'
  echo "--- name server"; cat "/etc/netns/ml-$1/resolv.conf"
}

map() {
  cat <<'END'

   visitor 198.51.100.10                                            MERIDIAN'S CLOUD NETWORK 10.20.0.0/16
          |                                                     .----------------------------------------------.
          |                                                     |                                              |
   [ internet ]---------------- 203.0.113.10 ---------------[ edge ]--- public 10.20.1.0/24 --- web 10.20.1.10 |
          |                                                     | name server 10.20.0.2             shop :8000 |
          |                                                     |                                              |
          |                                                     '------ private 10.20.2.0/24 -- db 10.20.2.10  |
          |                                                                                    database :5432  |
          |                                                                                                    |
     203.0.113.20                                               '----------------------------------------------'
      [ office ]--- 192.168.10.0/24 --- legacy 192.168.10.5 (the old SQL Server in Pune, :1433)

   edge   translates 203.0.113.10:80 to web:8000, and hides web and db behind its own address when they call out
   db     accepts only 10.20.1.0/24 on port 5432
   office lets connections out, and nobody in
END
}

story=("" \
  "Customers wait, and then see an error. Yesterday somebody \"cleaned up\" the web server." \
  "The shop page says that the database does not answer. The database team swears that it is running." \
  "The web server was restarted. Customers get an error at once, but on the server itself everything looks fine." \
  "After a change on the database server, web and db cannot talk any more. Both can reach their own router." \
  "The database moved, says the page. But the database server is where it always was." \
  "Customers are happy. But the database server has not installed any updates for a week." \
  "Nothing works for customers. All servers are up, and all of them can reach their own router." \
  "Some customers say: the home page works, but the catalogue never finishes loading.")
hints=("" \
  "netlab.sh look web. How does a packet leave this computer?" \
  "on db: nft list ruleset. Compare the addresses with the map." \
  "netlab.sh look web. On which address does the program listen?" \
  "netlab.sh look db. Which computers does db believe to be on its own cable?" \
  "on web: getent hosts db.meridian.internal" \
  "on edge: nft list ruleset. What happens to a sender address like 10.20.2.10 on the internet?" \
  "on edge: sysctl net.ipv4.ip_forward. What makes a computer a router?" \
  "on edge: ip -s link and nft list ruleset. Small packets pass, full packets do not. Who should tell the sender?")
answers=("" \
  "The default route of web is gone. Fix:|netlab.sh shell web|ip route add default via 10.20.1.1" \
  "The firewall of db allows 10.20.11.0/24, a typing error. Fix:|netlab.sh shell db|nft add rule inet filter input ip saddr 10.20.1.0/24 tcp dport 5432 accept" \
  "The shop listens on 127.0.0.1, so only the server itself can reach it. Fix (outside, not in a shell):|host|$0 restart-shop 0.0.0.0" \
  "db has the network mask /16. So it looks for web on its own cable and never asks the router. Fix:|netlab.sh shell db|ip addr del 10.20.2.10/16 dev private; ip addr add 10.20.2.10/24 dev private; ip route add default via 10.20.2.1" \
  "The name db.meridian.internal points to 10.20.2.11. Fix (outside, not in a shell):|host|sed -i s/10.20.2.11/10.20.2.10/ $run/internal.json" \
  "edge no longer hides the inner addresses (NAT). The internet does not know where 10.20.2.10 is. Fix:|netlab.sh shell edge|nft add rule ip nat out oifname cloud masquerade" \
  "edge does not pass on packets any more. Fix:|netlab.sh shell edge|sysctl -w net.ipv4.ip_forward=1" \
  "One cable on the way takes only packets up to 1300 bytes. The router there says so with an ICMP message, but edge drops all ICMP. Fix:|netlab.sh shell edge|nft delete table ip noicmp")

breaks() {
  [[ ${1:-} =~ ^[1-8]$ ]] || die "Which one? A number from 1 to 8."
  case $1 in
    1) ip -n ml-web route del default ;;
    2) on db nft flush chain inet filter input
       on db nft -f - <<<'add rule inet filter input iifname "lo" accept
add rule inet filter input ct state established,related accept
add rule inet filter input icmp type echo-request accept
add rule inet filter input ip saddr 10.20.11.0/24 tcp dport 5432 accept' ;;
    3) serve web shop 127.0.0.1; sleep 0.5 ;;
    4) ip -n ml-db addr del 10.20.2.10/24 dev private; ip -n ml-db addr add 10.20.2.10/16 dev private; ip -n ml-db route add default via 10.20.2.1 ;;
    5) sed -i 's/"db.meridian.internal": "10.20.2.10"/"db.meridian.internal": "10.20.2.11"/' "$run/internal.json" ;;
    6) on edge nft flush chain ip nat out ;;
    7) on edge sysctl -qw net.ipv4.ip_forward=0 ;;
    8) ip -n ml-internet link set home mtu 1300
       on edge nft -f - <<<'table ip noicmp {
  chain silent { type filter hook prerouting priority -300; icmp type destination-unreachable drop; }
}' ;;
  esac
  printf '\nTicket %s: %s\n\nStart with "%s test". When you found and fixed it, the test shows 0 problems again.\n' "$1" "${story[$1]}" "$0"
}

[[ $# -gt 0 ]] || { sed -n '2,/^set/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
if [[ $1 == map ]]; then map; exit; fi
[[ $EUID -eq 0 ]] || die "Please use sudo: only the administrator may build networks."
for tool in ip nft python3 curl ss; do command -v "$tool" >/dev/null || die "Please install \"$tool\" first (packages: iproute2, nftables, python3, curl), or use the container: see README"; done
case $1 in
  up | down | look) "$@" ;;
  test) check ;;
  shell) on "${2:?Which computer?}" env PS1="[$2] # " bash --norc ;;
  break) breaks "${2:-}" ;;
  hint) echo "${hints[${2:?Which number?}]}" ;;
  answer) tr '|' '\n' <<<"${answers[${2:?Which number?}]}" | sed '2,$s/^/  /; 2s/^  host$/  (in your normal terminal)/' ;;
  restart-shop) serve web shop "${2:-0.0.0.0}"; sleep 0.5 ;;
  *) die "I do not know \"$1\". Start without a word to see the help." ;;
esac
