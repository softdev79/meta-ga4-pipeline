#!/usr/bin/env bash
# Make the secrets of this installation once. They go to .env, which git ignores.   ./secrets.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
if [[ -f .env ]]; then echo ".env exists already. I keep it."; exit; fi
random() { python3 -c "import secrets; print(secrets.token_hex($1))"; }
umask 077
cat >.env <<END
POSTGRES_PASSWORD=$(random 16)
JWT_SECRET=$(random 32)
WEBHOOK_SECRET=$(random 32)
DEMO_PASSWORD=$(random 5)
SWIFTSHIP_KEY=$(random 16)
DESKPOINT_SECRET=$(random 16)
END
echo "Wrote .env. Log in to the dashboard as priya with the password $(grep DEMO .env | cut -d= -f2)"
