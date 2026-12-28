# A small Linux server with the usual mistakes, to practise on. Never use it for anything else: its passwords are public!
ARG BASE=ubuntu:24.04
FROM ${BASE}
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      systemd systemd-sysv dbus openssh-server sudo cron logrotate nftables iproute2 iputils-ping dnsutils tcpdump netcat-openbsd \
      procps psmisc lsof strace file jq sqlite3 curl ca-certificates openssl python3 git less nano vim-tiny man-db shellcheck \
 && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY shop.py /srv/shop/shop.py
RUN sqlite3 /srv/shop/shop.db "CREATE TABLE orders (id INTEGER PRIMARY KEY, paise INTEGER); WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 12000) INSERT INTO orders SELECT i, i * 100 FROM n;" \
 # ---- the mistakes. Read them only after you tried to find them yourself. ----
 && printf 'PermitRootLogin yes\nPasswordAuthentication yes\nMaxAuthTries 20\n' > /etc/ssh/sshd_config.d/50-old-admin.conf \
 && useradd -m -s /bin/bash shopadmin && echo 'shopadmin:shop2019' | chpasswd && echo 'shopadmin ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/90-shopadmin \
 && useradd -o -u 0 -g 0 -M -s /bin/bash support2 && echo 'support2:support2' | chpasswd \
 && printf 'SHOP_DB=/srv/shop/shop.db\nPAYMENT_KEY=not-a-real-key\n' > /srv/shop/shop.env && chmod 644 /srv/shop/shop.env \
 && printf '#!/bin/sh\nfind /tmp -type f -mtime +3 -delete\n' > /usr/local/bin/cleanup.sh && chmod 777 /usr/local/bin/cleanup.sh && echo '*/10 * * * * root /usr/local/bin/cleanup.sh' > /etc/cron.d/cleanup \
 && printf '[Unit]\nDescription=Share some files for a minute\n[Service]\nExecStart=/usr/bin/python3 -m http.server 9000 --directory /srv/shop\n[Install]\nWantedBy=multi-user.target\n' > /etc/systemd/system/old-share.service \
 && systemctl enable old-share.service ssh.service \
 && systemctl mask systemd-resolved.service systemd-udevd.service getty.target console-getty.service && systemctl set-default multi-user.target

STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
