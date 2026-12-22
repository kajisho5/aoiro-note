#!/usr/bin/env bash
# サイトを public/ に作り、公開前の確認まで行う。手元でもGitHub Actionsでも同じ手順
set -euo pipefail
cd "$(dirname "$0")/.."
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install --quiet --disable-pip-version-check -r tools/requirements.txt
.venv/bin/python tools/prepare.py
TZ=Asia/Tokyo .venv/bin/hugo --cleanDestinationDir
.venv/bin/python tools/check.py
