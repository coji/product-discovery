#!/usr/bin/env python3
"""
lint_bet.py - 企画ブリーフ・bet.yaml のスロップ検知および必須構造チェッカー

AIが陥りがちな「抽象バズワードだらけの企画スロップ」「証拠ラベル漏れ」
「代替案（何もしない・Excel等）の欠落」「Kill criteria の欠落」を機械的に検出する。
Python標準ライブラリのみ使用。
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

SLOP_TERMS = [
    "DX需要",
    "DX推進",
    "UX向上",
    "UXを向上",
    "シナジー",
    "本質的価値",
    "ゲームチェンジャー",
    "イノベーションを起こす",
    "付加価値を提供",
    "顧客に寄り添う",
    "トータルサポート",
    "ワンストップで解決",
    "高いニーズがある",
    "ニーズが高い",
    "市場が急拡大",
    "win-win",
    "パラダイムシフト",
    "革新的なソリューション",
]

EVIDENCE_LABELS = [
    "[一次事実]",
    "[推計]",
    "[仮説]",
    "[未検証]",
    "一次事実",
    "推計",
    "仮説",
]

STATUS_QUO_TERMS = [
    "何もしない",
    "現状維持",
    "Excel",
    "エクセル",
    "スプレッドシート",
    "人力",
    "手作業",
    "我慢",
]

KILL_CRITERIA_TERMS = [
    "kill_criteria",
    "Kill criteria",
    "撤退基準",
    "撤退条件",
    "見送り基準",
    "反証条件",
    "中止基準",
]


def lint_text(text: str) -> Dict[str, Any]:
    lines = text.splitlines()
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    # 1. 抽象スロップ語彙チェック
    for idx, line in enumerate(lines, start=1):
        for term in SLOP_TERMS:
            if term.lower() in line.lower():
                warnings.append({
                    "rule": "no-strategy-slop",
                    "line": idx,
                    "detail": f"抽象スロップ語彙「{term}」を検出。具体的な顧客行動や数値に置き換えてください。",
                })

    # 2. 証拠ラベルの存在チェック
    if not any(label in text for label in EVIDENCE_LABELS):
        errors.append({
            "rule": "evidence-label-required",
            "line": 0,
            "detail": "証拠ラベル（[一次事実] / [推計] / [仮説] / [未検証]）が見つかりません。",
        })

    # 3. 最大の競合（現状維持・Excel・人力）の検討チェック
    if not any(term.lower() in text.lower() for term in STATUS_QUO_TERMS):
        errors.append({
            "rule": "status-quo-alternative-required",
            "line": 0,
            "detail": "最大の競合である「何もしない・現状維持・Excel・人力」への言及がありません。",
        })

    # 4. Kill criteria（撤退・反証条件）のチェック
    if not any(term.lower() in text.lower() for term in KILL_CRITERIA_TERMS):
        errors.append({
            "rule": "kill-criteria-required",
            "line": 0,
            "detail": "Kill criteria（撤退基準・反証条件）の記述がありません。",
        })

    # 5. 具体数値（KPI・金額・割合等）の存在チェック
    has_concrete_number = bool(re.search(r"\d+(?:,\d+)*(?:\.\d+)?\s*(?:円|万円|%|社|人|件|ヶ月|日|週間|時間|x|倍)", text))
    if not has_concrete_number:
        warnings.append({
            "rule": "concrete-numbers-recommended",
            "line": 0,
            "detail": "具体的な数値（金額・%・件数・期間など）が見つかりません。KPIや実験基準を数値化してください。",
        })

    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    return {
        "status": status,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="企画ブリーフや bet.yaml のスロップ・構造漏れを検査します。")
    parser.add_argument("file", help="検査対象ファイル（.md または .yaml）")
    parser.add_argument("--json", action="store_true", help="JSON形式で出力")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_file():
        print(f"Error: ファイルが見つかりません: {args.file}", file=sys.stderr)
        return 2

    text = path.read_text(encoding="utf-8")
    result = lint_text(text)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== Discovery Bet Lint [{result['status']}] ({path.name}) ===")
        for err in result["errors"]:
            loc = f"L{err['line']}" if err["line"] else "全体"
            print(f"[ERROR] ({err['rule']}) {loc}: {err['detail']}")
        for warn in result["warnings"]:
            loc = f"L{warn['line']}" if warn["line"] else "全体"
            print(f"[WARN]  ({warn['rule']}) {loc}: {warn['detail']}")
        if not result["errors"] and not result["warnings"]:
            print("問題は検出されませんでした。")

    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
