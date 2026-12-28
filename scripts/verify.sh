#!/usr/bin/env bash
# 根目录薄封装：真正的核验逻辑在 Enclavis_For_AI/scripts/verify.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec bash "$ROOT/Enclavis_For_AI/scripts/verify.sh" "${1:-$ROOT/Enclavis工作台.html}"
