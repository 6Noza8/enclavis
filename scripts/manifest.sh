#!/usr/bin/env bash
# 重算 MANIFEST.sha256（只覆盖当前在用文件，不扫历史报告与截图）
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
FILES="
Enclavis工作台.html
README.md
AGENTS.md
VERSION.json
Enclavis工作台-使用指南.md
Enclavis_For_AI/Enclavis工作台-使用指南.md
Enclavis-文件谱系梳理.md
Enclavis-AI使用指南.md
Enclavis_For_AI/README.md
Enclavis_For_AI/VERSION.json
Enclavis_For_AI/SKILL.md
Enclavis_For_AI/syntax.md
Enclavis_For_AI/errors.md
Enclavis_For_AI/transpiler.md
Enclavis_For_AI/Enclavis-AI使用指南.md
Enclavis_For_AI/api/api_surface.json
Enclavis_For_AI/api/signatures.md
Enclavis_For_AI/references/api_surface.json
Enclavis_For_AI/references/signatures.md
Enclavis_For_AI/scripts/run_enclavis.py
Enclavis_For_AI/scripts/extract_api.py
Enclavis_For_AI/scripts/audit_workbench.py
Enclavis_For_AI/scripts/verify.sh
Enclavis_For_AI/scripts/xcheck.js
Enclavis_For_AI/scripts/baseline.js
Enclavis_For_AI/scripts/ctlcheck.js
Enclavis_For_AI/scripts/ui_smoke.py
Enclavis_For_AI/examples/smoke.encl
Enclavis_For_AI/examples/圣诞树.encl
examples/README.md
examples/圣诞树.encl
examples/猜数字.encl
examples/Enclavis暴力解码示例.encl
scripts/verify.sh
scripts/manifest.sh
"
# 目录型文件（转译用例 + 十八示例基线）
GLOBS="$(ls Enclavis_For_AI/scripts/xcases/*.encl Enclavis_For_AI/scripts/baseline/* 2>/dev/null || true)"
{
  echo "# MANIFEST.sha256 · Enclavis 工作台 v2.4.5 · 由 scripts/manifest.sh 生成，勿手改"
  echo "# 校验: sha256sum -c MANIFEST.sha256"
  for f in $FILES $GLOBS; do [ -f "$f" ] && sha256sum "$f"; done
} > MANIFEST.sha256
echo "已写入 MANIFEST.sha256（$(grep -vc '^#' MANIFEST.sha256) 个文件）"
