#!/usr/bin/env bash
# Look at this computer and compare it with our rules. Changes nothing.
#
#   sudo ./audit.sh [--allow "22 8000"] [--json]
#
# --allow   the ports that may be open to other computers. Everything else that listens is a finding.
# Exit code: the number of findings (so 0 means: all good).
source "$(dirname "$(readlink -f "$0")")/lib.sh"

allow="22" json=""
while (($#)); do
  case $1 in
    --allow) allow=$2; shift 2 ;;
    --json) json=yes; shift ;;
    *) die "I do not know the option $1. See the first lines of this file." ;;
  esac
done
only_root

findings=0
report() {                      # report RESULT ID TEXT [HOW TO FIX]
  [[ $1 == FAIL ]] && findings=$((findings + 1))
  if [[ -n $json ]]; then
    printf '{"result": "%s", "check": "%s", "text": "%s"}\n' "$1" "$2" "${3//\"/\'}"
  else
    printf '%-5s %-16s %s\n' "$1" "$2" "$3"
    if [[ $1 == FAIL && -n ${4:-} ]]; then printf '%23s-> %s\n' "" "$4"; fi
  fi
}
check() {                       # check ID "text if good" "text if bad" "how to fix" command ...
  if "${@:5}" >/dev/null 2>&1; then report PASS "$1" "$2"; else report FAIL "$1" "$3" "$4"; fi
}

# ---- who can log in? ------------------------------------------------------------------------------------------------
if command -v sshd >/dev/null; then
  mkdir -p /run/sshd                                        # Ubuntu makes this folder only when the service starts
  ssh_settings=$(sshd -T -C user=root,host=x,addr=127.0.0.1 2>/dev/null || true)     # the settings that really count, after all include files
  ssh_is() { grep -qiE "^$1 ($2)$" <<<"$ssh_settings"; }
  check ssh-root     "root cannot log in over SSH"        "root can log in over SSH"            "PermitRootLogin no"         ssh_is permitrootlogin no
  check ssh-password "SSH accepts keys only"              "SSH accepts passwords"               "PasswordAuthentication no"  ssh_is passwordauthentication no
  check ssh-tries    "at most 4 tries per SSH connection" "too many tries per SSH connection"   "MaxAuthTries 4"             ssh_is maxauthtries '[1-4]'
else
  report SKIP ssh "SSH is not installed. That is the safest SSH."
fi
no_empty_password() { ! awk -F: '$2 == "" { found = 1 } END { exit !found }' /etc/shadow; }
only_one_root()     { [[ $(awk -F: '$3 == 0' /etc/passwd | wc -l) -eq 1 ]]; }
check empty-password "every account needs a password or a key" "an account has an empty password" "passwd -l NAME" no_empty_password
check second-root    "only root has the user number 0" "another account has all rights of root" "look at it with: awk -F: '\$3 == 0' /etc/passwd" only_one_root
free_sudo=$(grep -rhsE '^[^#]*NOPASSWD' /etc/sudoers /etc/sudoers.d | awk '{print $1}' | sort -u | grep -vxE 'ec2-user|ubuntu|ssm-user' | paste -sd' ' || true)
if [[ -z $free_sudo ]]; then report PASS sudo "nobody else gets root rights without a password"
else report FAIL sudo "root rights without a password: $free_sudo" "remove the line below /etc/sudoers.d"; fi

# ---- what can be reached from outside? ----------------------------------------------------------------------------------
open_ports=$(ss -tlnH | awk '$4 !~ /^(127\.|\[::1\])/ { n = split($4, p, ":"); print p[n] }' | sort -un)
surprise=""
for port in $open_ports; do [[ " $allow " == *" $port "* ]] || surprise+="$port "; done
if [[ -z $open_ports ]]; then report PASS open-ports "no program listens for other computers"
elif [[ -z $surprise ]]; then report PASS open-ports "only these ports are open to others: ${open_ports//$'\n'/ }"
else report FAIL open-ports "these ports are open to others, but not on the list: ${surprise% }" "ss -tlnp shows the program. Stop it, or let it listen on 127.0.0.1"; fi
firewall_drops() { [[ $(nft list ruleset) =~ hook\ input[^\;]*\;\ policy\ drop ]]; }
check firewall "the firewall blocks everything that we did not allow" "no firewall, or it lets everything in" "harden.sh writes one" firewall_drops

# ---- updates, time and logs ------------------------------------------------------------------------------------------------
updates_on() { systemctl is-enabled --quiet meridian-updates.timer || systemctl is-enabled --quiet unattended-upgrades.service; }
check updates "security updates arrive by themselves" "nobody installs security updates" "harden.sh sets up a timer" updates_on
if [[ -e /var/run/reboot-required ]] || { command -v needs-restarting >/dev/null && ! needs-restarting -r >/dev/null 2>&1; }; then
  report FAIL restart "an update waits for a restart" "plan a restart"
else report PASS restart "no update waits for a restart"; fi
logs_stay() { [[ -d /var/log/journal ]]; }
logs_limited() { grep -qs '^SystemMaxUse=' /etc/systemd/journald.conf /etc/systemd/journald.conf.d/*.conf; }
check logs-stay  "logs survive a restart"   "logs are lost at every restart" "Storage=persistent in journald.conf" logs_stay
check logs-limit "logs cannot fill the disk" "logs can fill the disk"       "SystemMaxUse=500M in journald.conf"  logs_limited

# ---- files --------------------------------------------------------------------------------------------------------------------
everybody_writes=$(find /etc /opt /srv /usr/local -xdev -type f -perm -0002 2>/dev/null | first 5 | paste -sd' ')
if [[ -z $everybody_writes ]]; then report PASS file-rights "no program or setting can be changed by everybody"
else report FAIL file-rights "everybody may change: $everybody_writes" "chmod o-w FILE"; fi
open_secrets=$(find /etc /opt /srv /home /root -xdev -type f \( -name '*.env' -o -name '.env' -o -name '*.pem' -o -name '*.key' -o -name 'id_rsa' -o -name 'id_ed25519' \) -perm -0004 \
  -not -path '*/pki/*' -not -path '*/ssl/certs/*' -not -path '*/ca-certificates/*' 2>/dev/null | first 5 | paste -sd' ')
if [[ -z $open_secrets ]]; then report PASS secrets "no key or .env file is readable by everybody"
else report FAIL secrets "everybody can read: $open_secrets" "chmod 600 FILE"; fi

# ---- the kernel, the disk, the cloud ---------------------------------------------------------------------------------------------
kernel_is() { [[ $(sysctl -n "$1" 2>/dev/null) == "$2" ]]; }
check spoofed "packets with a false sender are dropped"    "packets with a false sender are accepted"   "net.ipv4.conf.all.rp_filter=1"        kernel_is net.ipv4.conf.all.rp_filter 1
check redirect "nobody can change our routes from outside" "other computers may change our routes"      "net.ipv4.conf.all.accept_redirects=0" kernel_is net.ipv4.conf.all.accept_redirects 0
used=$(df --output=pcent / | tail -n 1 | tr -dc 0-9)
if ((used < 85)); then report PASS disk "the disk is $used% full"; else report FAIL disk "the disk is $used% full" "du -xh / | sort -h | tail"; fi
if [[ $(cat /sys/class/dmi/id/sys_vendor 2>/dev/null) == "Amazon EC2" ]]; then
  # The old way (without a token) lets a tricked web application hand out the rights of this machine.
  answer=$(curl -s -m 2 -o /dev/null -w '%{http_code}' http://169.254.169.254/latest/meta-data/ || true)
  if [[ $answer == 401 ]]; then report PASS metadata "the metadata service wants a token (IMDSv2)"
  else report FAIL metadata "the metadata service answers without a token" "set HttpTokens to required"; fi
fi

[[ -n $json ]] || printf '\n%s findings\n' "$findings"
exit "$((findings > 100 ? 100 : findings))"
