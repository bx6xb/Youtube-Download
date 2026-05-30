#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "Installing ydl..."

if command -v pipx >/dev/null 2>&1; then
  pipx install --force "$ROOT"
else
  python3 -m pip install --upgrade pip
  python3 -m pip install "$ROOT"
fi

echo ""
echo "Done! Run: ydl links.example.txt"
echo "Copy .env.example to .env and edit your tag folders first."
