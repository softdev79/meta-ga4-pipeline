#!/usr/bin/env bash
# requirements/*.in says what we want ("fastapi, some 0.170 version"). requirements/*.txt says what we got, with every package behind it.
# The images are built from the .txt files. So the same commit gives the same image, today and in a year.
#
#   ./lock.sh            write all .txt files again, with the newest versions that fit
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/requirements"
for file in *.in; do
  echo "# Made by lock.sh from $file. Do not change it by hand." >"${file%.in}.new"
  docker run --rm -i "${PYTHON:-python:3.13-slim}" sh -c 'cat >/tmp/in && pip install -q --root-user-action=ignore --disable-pip-version-check -r /tmp/in && pip freeze' <"$file" >>"${file%.in}.new"
  mv "${file%.in}.new" "${file%.in}.txt"
  echo "${file%.in}: $(grep -c == "${file%.in}.txt") packages"
done
