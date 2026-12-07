# AGENTS.md

このリポジトリは `coji/product-discovery`（Agent Skill パッケージ）を管理・配布するためのものです。

## 構造ルール

- すべてのスキルは `skills/<kebab-case-name>/SKILL.md` に配置する。
- `skills/product-discovery/SKILL.md` は Router（第1層）であり、Playbook や Principle の本文を直接埋め込まない（索引と共通規約だけを保つ）。
- スクリプト（`skills/product-discovery/scripts/*.py`）は Python 3 標準ライブラリのみに依存させ、外部パッケージなしで動く状態を維持する。
- 新しいルールや原則を追加するときは、`evals/cases/` と `evals/rubric.md` で出力が実際に改善することを確かめる。改善しない記述は削る。

## 配布前チェック

変更を加えたら、コミット前に必ず次を実行する。

```bash
./dev/check-skill.sh
```
