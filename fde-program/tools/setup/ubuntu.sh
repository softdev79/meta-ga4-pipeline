#!/usr/bin/env bash
# Installs what the labs need on Ubuntu 24.04 or newer, also inside WSL2 on Windows. Read it before you run it.
#
#   ./ubuntu.sh            everything
#   ./ubuntu.sh base       only for Modules 1 to 9: Python, Git, jq, Docker, Node
#
# You can run it again at any time: what is already there stays.
set -euo pipefail

NODE=22 TERRAFORM=1.17.3 KUBECTL=1.38.0
HERE="$(cd "$(dirname "$0")" && pwd)"
SUDO=$([ "$(id -u)" = 0 ] && echo "" || echo sudo)
case "$(uname -m)" in x86_64) ARCH=amd64 AWS=x86_64 NODE_ARCH=x64 ;; aarch64) ARCH=arm64 AWS=aarch64 NODE_ARCH=arm64 ;; *) echo "I do not know the processor $(uname -m)"; exit 1 ;; esac
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
say() { printf '\n== %s\n' "$*"; }

say "Python, Git and small helpers"
$SUDO apt-get update -qq
$SUDO apt-get install -y -qq python3-venv python3-pip git curl ca-certificates jq unzip xz-utils make openssl shellcheck >/dev/null

if ! command -v docker >/dev/null; then
  say "Docker"
  $SUDO apt-get install -y -qq docker.io docker-compose-v2 docker-buildx >/dev/null
  if [ -n "$SUDO" ]; then $SUDO usermod -aG docker "$USER"; echo "Close this terminal and open a new one, so that Docker knows you."; fi
fi

if ! { command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge "$NODE" ]; }; then
  say "Node.js $NODE"
  curl -fsSL "https://nodejs.org/dist/latest-v$NODE.x/SHASUMS256.txt" -o "$WORK/sums"
  file=$(grep -o "node-v[0-9.]*-linux-$NODE_ARCH.tar.xz" "$WORK/sums")
  curl -fsSL "https://nodejs.org/dist/latest-v$NODE.x/$file" -o "$WORK/$file"
  (cd "$WORK" && grep " $file\$" sums | sha256sum -c --quiet)
  $SUDO tar -xJf "$WORK/$file" -C /usr/local --strip-components=1 --exclude='*.md' --exclude=LICENSE
fi

if [ "${1:-all}" != base ]; then
  if ! command -v aws >/dev/null; then
    say "AWS CLI"
    curl -fsSL "https://awscli.amazonaws.com/awscli-exe-linux-$AWS.zip" -o "$WORK/aws.zip"
    unzip -q "$WORK/aws.zip" -d "$WORK" && $SUDO "$WORK/aws/install" >/dev/null
  fi
  if ! command -v terraform >/dev/null; then
    say "Terraform $TERRAFORM"
    file="terraform_${TERRAFORM}_linux_$ARCH.zip"; from="https://releases.hashicorp.com/terraform/$TERRAFORM"
    curl -fsSL "$from/$file" -o "$WORK/$file"
    (cd "$WORK" && curl -fsSL "$from/terraform_${TERRAFORM}_SHA256SUMS" | grep " $file\$" | sha256sum -c --quiet && unzip -q -o "$file" terraform)
    $SUDO install "$WORK/terraform" /usr/local/bin/terraform
  fi
  if ! command -v kubectl >/dev/null; then
    say "kubectl $KUBECTL"
    from="https://dl.k8s.io/release/v$KUBECTL/bin/linux/$ARCH/kubectl"
    curl -fsSL "$from" -o "$WORK/kubectl"
    echo "$(curl -fsSL "$from.sha256")  $WORK/kubectl" | sha256sum -c --quiet
    $SUDO install "$WORK/kubectl" /usr/local/bin/kubectl
  fi
fi

say "What you have now"
"$HERE/check.sh" || true
