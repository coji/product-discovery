#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "=== 1. Checking JSON syntax ==="
python3 -c 'import json; json.load(open(".cursor-plugin/plugin.json", encoding="utf-8")); print("plugin.json: OK")'

echo "=== 2. Checking SKILL.md frontmatter & naming ==="
python3 - << 'EOF'
import json
import re
from pathlib import Path

root = Path(".")
plugin = json.loads((root / ".cursor-plugin/plugin.json").read_text(encoding="utf-8"))

for rel in plugin["skills"]:
    skill_dir = root / rel
    skill_md = skill_dir / "SKILL.md"
    assert skill_md.is_file(), f"Missing SKILL.md: {skill_md}"
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"Missing YAML frontmatter: {skill_md}"
    parts = text.split("---\n", 2)
    assert len(parts) >= 3, f"Unclosed YAML frontmatter: {skill_md}"
    fm = parts[1]
    name_m = re.search(r"^name:\s*([a-z0-9-]+)\s*$", fm, re.M)
    assert name_m, f"Invalid or missing name in {skill_md}"
    name = name_m.group(1)
    assert name == skill_dir.name, f"Folder name {skill_dir.name} != frontmatter name {name}"
    assert "description:" in fm, f"Missing description in {skill_md}"
    assert "—" not in text and "–" not in text, f"Found em/en-dash in {skill_md}"
    lines = text.splitlines()
    assert len(lines) <= 500, f"{skill_md} exceeds 500 lines ({len(lines)})"
    print(f"SKILL.md OK: {rel} ({len(lines)} lines)")

for pb in ["explore.md", "diagnose.md", "stress-test.md", "decide.md"]:
    p = root / "skills/product-discovery/playbooks" / pb
    assert p.is_file(), f"Missing playbook: {p}"
    print(f"Playbook OK: {p}")
EOF

echo "=== 3. Testing unit_econ.py ==="
python3 skills/product-discovery/scripts/unit_econ.py --price 10000 --margin 0.8 --churn 0.04 --cac 30000 --fixed-cost 300000 --json > /dev/null
echo "unit_econ.py PASS case: OK"

set +e
python3 skills/product-discovery/scripts/unit_econ.py --price 980 --margin 0.8 --churn 0.10 --cac 15000 --json > /dev/null
CODE=$?
set -e
if [ "$CODE" -ne 1 ]; then
  echo "Expected FAIL exit code 1 for bad unit economics, got $CODE" >&2
  exit 1
fi
echo "unit_econ.py FAIL detection: OK"

echo "=== 4. Testing lint_bet.py ==="
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

cat << 'EOF' > "$TMP_DIR/bad.md"
# すごい企画
DX需要が高く、UX向上とシナジーで革新的なソリューションを提供します。
EOF

set +e
python3 skills/product-discovery/scripts/lint_bet.py "$TMP_DIR/bad.md" > /dev/null
BAD_CODE=$?
set -e
if [ "$BAD_CODE" -ne 1 ]; then
  echo "Expected FAIL exit code 1 for sloppy brief, got $BAD_CODE" >&2
  exit 1
fi
echo "lint_bet.py FAIL detection: OK"

cat << 'EOF' > "$TMP_DIR/good.md"
# 検証ブリーフ
- 対象: 社員50名未満の精密板金工場 [仮説]
- 代替案: 何もしない（現状維持）、Excel台帳での手作業管理 [一次事実]
- KPI: 月額30,000円、月次解約率3% [推計]
- Kill criteria: 1週間で5社中2社以上から有償トライアル申込がなければ撤退
EOF

python3 skills/product-discovery/scripts/lint_bet.py "$TMP_DIR/good.md" > /dev/null
echo "lint_bet.py PASS case: OK"

echo "=== All checks passed! ==="
