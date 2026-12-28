#!/usr/bin/env bash
# Make a new Linux server safe. Works on Amazon Linux 2023 and on Ubuntu 24.04.
#
#   sudo ./harden.sh                         shows what it would change, and changes nothing
#   sudo ./harden.sh --apply                 makes the changes
#   sudo ./harden.sh --apply --allow "22 8000" --yes
#
# --allow   ports that others may reach (default: 22)          --yes   do not ask, for example in a boot script
# Run it as often as you like: the second run finds nothing to do.
source "$(dirname "$(readlink -f "$0")")/lib.sh"

apply="" allow="22" yes=""
while (($#)); do
  case $1 in
    --apply) apply=yes; shift ;;
    --allow) allow=$2; shift 2 ;;
    --yes) yes=yes; shift ;;
    *) die "I do not know the option $1. See the first lines of this file." ;;
  esac
done
[[ $allow =~ ^[0-9\ ]*$ ]] || die "--allow needs port numbers, for example --allow \"22 8000\""
only_root
need systemctl sysctl
changes=0
install_package() {             # both kinds of Linux
  if command -v dnf >/dev/null; then dnf -q -y install "$1"; else apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$1"; fi >/dev/null
}
if ! command -v nft >/dev/null; then        # the firewall program is not a part of every Linux
  if [[ -n $apply ]]; then install_package nftables; need nft
  else echo "would install nftables"; fi
fi

put() {                         # put FILE MODE < content     writes the file only if it is different. Returns 0 when something changed.
  local file=$1 mode=$2 new
  new=$(mktemp)
  cat >"$new"
  if [[ -f $file ]] && cmp -s "$new" "$file" && [[ $(stat -c %a "$file") == "$mode" ]]; then rm "$new"; return 1; fi
  changes=$((changes + 1))
  if [[ -z $apply ]]; then
    echo "would write $file"
    diff -u "$([[ -f $file ]] && echo "$file" || echo /dev/null)" "$new" | sed -n '3,$s/^/    /p' || true
    rm "$new"
    return 1
  fi
  if [[ -f $file ]]; then cp -a "$file" "$file.before-$(date +%Y%m%d%H%M%S)"; fi
  install -D -m "$mode" "$new" "$file"
  rm "$new"
  info "wrote $file"
}

# ---- 1. SSH: keys only, and never as root -----------------------------------------------------------------------------------
if command -v sshd >/dev/null; then
  if [[ -n ${SSH_CONNECTION:-} && -n $apply ]] && ! grep -rqs . /home/*/.ssh/authorized_keys; then
    die "You are connected over SSH, and no account has a key. After this change nobody could log in. Copy a key first (ssh-copy-id)."
  fi
  if put /etc/ssh/sshd_config.d/01-meridian.conf 600 <<'END'
# The first value wins, and files are read in alphabetical order. So 01 beats a 50 that somebody else left here.
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
MaxAuthTries 4
LoginGraceTime 30
X11Forwarding no
AllowAgentForwarding no
ClientAliveInterval 300
END
  then
    mkdir -p /run/sshd
    sshd -t || { rm /etc/ssh/sshd_config.d/01-meridian.conf; die "sshd does not like the new settings, so I removed them again."; }
    systemctl reload sshd 2>/dev/null || systemctl reload ssh 2>/dev/null || true
  fi
fi

# ---- 2. Kernel: do not believe strange packets -------------------------------------------------------------------------------
if put /etc/sysctl.d/60-meridian.conf 644 <<'END'
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.default.rp_filter = 1
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.tcp_syncookies = 1
kernel.dmesg_restrict = 1
fs.protected_symlinks = 1
END
then sysctl -q -p /etc/sysctl.d/60-meridian.conf || warn "the kernel refused a setting (normal inside a container)"; fi

# ---- 3. Logs: keep them, but never fill the disk ---------------------------------------------------------------------------------
if put /etc/systemd/journald.conf.d/60-meridian.conf 644 <<'END'
[Journal]
Storage=persistent
SystemMaxUse=500M
MaxRetentionSec=30day
END
then
  mkdir -p /var/log/journal
  systemctl restart systemd-journald
fi

# ---- 4. Updates --------------------------------------------------------------------------------------------------------------------
if command -v dnf >/dev/null; then
  # Amazon Linux 2023 stays on the package versions of its first day. Without --releasever=latest an update finds nothing, and says so politely.
  updated=""
  put /etc/systemd/system/meridian-updates.service 644 <<'END' && updated=yes
[Unit]
Description=Install security updates
Wants=network-online.target
After=network-online.target
[Service]
Type=oneshot
ExecStart=/usr/bin/dnf -y upgrade --security --releasever=latest
END
  put /etc/systemd/system/meridian-updates.timer 644 <<'END' && updated=yes
[Unit]
Description=Security updates every Sunday night
[Timer]
OnCalendar=Sun 03:30 Asia/Kolkata
RandomizedDelaySec=1h
Persistent=true
[Install]
WantedBy=timers.target
END
  if [[ -n $updated ]]; then systemctl daemon-reload; systemctl enable --now meridian-updates.timer; fi
elif ! systemctl is-enabled --quiet unattended-upgrades.service 2>/dev/null; then
  changes=$((changes + 1))
  if [[ -n $apply ]]; then
    install_package unattended-upgrades
    systemctl enable --now unattended-upgrades.service
    info "switched on unattended-upgrades"
  else echo "would install and switch on unattended-upgrades"; fi
fi

# ---- 5. Secrets: only for their owner ------------------------------------------------------------------------------------------------
while IFS= read -r file; do
  changes=$((changes + 1))
  if [[ -n $apply ]]; then chmod o-rwx "$file"; info "closed $file for others"; else echo "would close $file for others"; fi
done < <(find /etc /opt /srv -xdev -type f \( -name '*.env' -o -name '.env' \) -perm /0007 2>/dev/null)

# ---- 6. Firewall, last: here you can lock yourself out ----------------------------------------------------------------------------------
# We use our own table. "flush ruleset" would also delete the rules of Docker or Kubernetes.
ports=$(tr -s ' ' ',' <<<"${allow## }" | sed 's/^,//; s/,$//')
if put /etc/nftables/meridian.nft 600 <<END
table inet meridian
delete table inet meridian
table inet meridian {
  chain input {
    type filter hook input priority filter; policy drop;
    iif lo accept
    ct state established,related accept
    ct state invalid drop
    icmp type { echo-request, destination-unreachable, time-exceeded } accept
    icmpv6 type { echo-request, destination-unreachable, packet-too-big, time-exceeded, nd-neighbor-solicit, nd-neighbor-advert, nd-router-advert } accept
    ${ports:+tcp dport { $ports \} accept}
    limit rate 5/minute log prefix "blocked: "
  }
}
END
then
  nft -c -f /etc/nftables/meridian.nft || die "The firewall file has an error. Nothing was switched on."
  if [[ -z $yes ]]; then  # an undo button that presses itself
    systemd-run --quiet --on-active=2min --unit=meridian-firewall-undo nft delete table inet meridian
    info "The new firewall switches itself off in 2 minutes, in case it locks you out."
  fi
  nft -f /etc/nftables/meridian.nft
  if [[ -z $yes ]]; then
    read -r -p "Open a SECOND terminal and log in. Does it work? Type yes: " answer
    [[ $answer == yes ]] || die "Then I wait for the undo. Look at --allow."
    systemctl stop meridian-firewall-undo.timer
  fi
  put /etc/systemd/system/meridian-firewall.service 644 <<'END' || true
[Unit]
Description=Meridian firewall
Before=network-pre.target
Wants=network-pre.target
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/sbin/nft -f /etc/nftables/meridian.nft
ExecStop=/usr/sbin/nft delete table inet meridian
[Install]
WantedBy=multi-user.target
END
  systemctl daemon-reload
  systemctl enable --quiet meridian-firewall.service
fi

if ((changes == 0)); then echo "Nothing to do. This server already follows the rules."
elif [[ -z $apply ]]; then echo; echo "$changes changes. Nothing was done yet: run it again with --apply"
else info "$changes changes done. Now run audit.sh."; fi
