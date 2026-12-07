#!/usr/bin/env python3
"""
unit_econ.py - 事業企画のKPI・ユニットエコノミクス感度分析スクリプト

LLMの暗算や楽観試算を防ぎ、標準ケースと3つの悲観シナリオ（解約率2倍、CAC2倍、
単価30%減＋解約率1.5倍）での LTV/CAC・回収期間・損益分岐顧客数を決定論的に計算する。
Python標準ライブラリのみ使用。
"""

import argparse
import json
import math
import sys
from typing import Any, Dict


def evaluate_scenario(
    name: str,
    price: float,
    margin: float,
    churn: float,
    cac: float,
    fixed_cost: float,
) -> Dict[str, Any]:
    monthly_gross_profit = price * margin
    if churn <= 0:
        avg_lifetime_months = float("inf")
        ltv = float("inf")
    else:
        avg_lifetime_months = 1.0 / churn
        ltv = monthly_gross_profit * avg_lifetime_months

    if cac <= 0:
        ltv_cac = float("inf") if ltv > 0 else 0.0
        payback_months = 0.0
    else:
        ltv_cac = ltv / cac
        payback_months = cac / monthly_gross_profit if monthly_gross_profit > 0 else float("inf")

    if fixed_cost <= 0:
        breakeven_customers = 0
    elif monthly_gross_profit <= 0:
        breakeven_customers = -1
    else:
        breakeven_customers = math.ceil(fixed_cost / monthly_gross_profit)

    flags = []
    if monthly_gross_profit <= 0:
        flags.append("FAIL: 月次粗利が0以下")
    if ltv_cac < 1.0:
        flags.append("FAIL: LTV/CAC < 1.0（売るほど赤字）")
    elif ltv_cac < 3.0:
        flags.append("WARN: LTV/CAC < 3.0（健全目安の3.0未満）")
    if payback_months > 12.0:
        flags.append("WARN: CAC回収が12ヶ月超（キャッシュ圧迫リスク）")

    return {
        "scenario": name,
        "price": round(price, 2),
        "margin": round(margin, 4),
        "churn": round(churn, 4),
        "cac": round(cac, 2),
        "monthly_gross_profit": round(monthly_gross_profit, 2),
        "avg_lifetime_months": round(avg_lifetime_months, 2) if math.isfinite(avg_lifetime_months) else None,
        "ltv": round(ltv, 2) if math.isfinite(ltv) else None,
        "ltv_cac": round(ltv_cac, 2) if math.isfinite(ltv_cac) else None,
        "payback_months": round(payback_months, 2) if math.isfinite(payback_months) else None,
        "breakeven_customers": breakeven_customers,
        "flags": flags,
    }


def format_num(val: Any, suffix: str = "") -> str:
    if val is None:
        return "∞"
    if isinstance(val, int):
        return f"{val:,}{suffix}"
    return f"{val:,.1f}{suffix}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ユニットエコノミクスと悲観シナリオ感度分析を計算します。"
    )
    parser.add_argument("--price", type=float, required=True, help="月額単価（円または任意通貨）")
    parser.add_argument("--margin", type=float, default=0.8, help="粗利率 (0.0-1.0, 既定: 0.8)")
    parser.add_argument("--churn", type=float, required=True, help="月次解約率 (例: 0.05 = 5%%)")
    parser.add_argument("--cac", type=float, required=True, help="顧客獲得単価 CAC")
    parser.add_argument("--fixed-cost", type=float, default=0.0, help="月次固定費（人件費・インフラ等）")
    parser.add_argument("--json", action="store_true", help="JSON形式で出力")
    args = parser.parse_args()

    if args.price < 0 or args.cac < 0 or args.fixed_cost < 0:
        print("Error: price, cac, fixed-cost は0以上で指定してください。", file=sys.stderr)
        return 2
    if not (0.0 <= args.margin <= 1.0):
        print("Error: margin は 0.0〜1.0 の範囲で指定してください。", file=sys.stderr)
        return 2
    if not (0.0 < args.churn <= 1.0):
        print("Error: churn は 0.0より大きく 1.0以下で指定してください。", file=sys.stderr)
        return 2

    scenarios = [
        evaluate_scenario("標準 (Base)", args.price, args.margin, args.churn, args.cac, args.fixed_cost),
        evaluate_scenario("悲観1: 解約率2倍", args.price, args.margin, min(1.0, args.churn * 2.0), args.cac, args.fixed_cost),
        evaluate_scenario("悲観2: CAC2倍", args.price, args.margin, args.churn, args.cac * 2.0, args.fixed_cost),
        evaluate_scenario(
            "悲観3: 単価30%減+解約1.5倍",
            args.price * 0.7,
            args.margin,
            min(1.0, args.churn * 1.5),
            args.cac,
            args.fixed_cost,
        ),
    ]

    base = scenarios[0]
    worst = min(scenarios[1:], key=lambda s: s["ltv_cac"] if s["ltv_cac"] is not None else float("inf"))
    overall_status = "PASS"
    if any(f.startswith("FAIL") for f in base["flags"]):
        overall_status = "FAIL"
    elif any(f.startswith("FAIL") for f in worst["flags"]) or any(f.startswith("WARN") for f in base["flags"]):
        overall_status = "WARN"

    if args.json:
        print(json.dumps({"status": overall_status, "scenarios": scenarios}, ensure_ascii=False, indent=2))
    else:
        print(f"=== Unit Economics Sensitivity Check [{overall_status}] ===")
        print(
            f"入力: 月額={args.price:,.0f}, 粗利率={args.margin*100:.1f}%, "
            f"月次解約率={args.churn*100:.1f}%, CAC={args.cac:,.0f}, 月次固定費={args.fixed_cost:,.0f}\n"
        )
        print("| シナリオ | 月次粗利 | 平均継続 | LTV | LTV/CAC | 回収月数 | 損益分岐顧客数 | 判定 |")
        print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
        for s in scenarios:
            flag_str = " / ".join(s["flags"]) if s["flags"] else "OK"
            be_str = "不可" if s["breakeven_customers"] == -1 else format_num(s["breakeven_customers"], "社")
            print(
                f"| {s['scenario']} | {format_num(s['monthly_gross_profit'])} | "
                f"{format_num(s['avg_lifetime_months'], 'ヶ月')} | {format_num(s['ltv'])} | "
                f"{format_num(s['ltv_cac'], 'x')} | {format_num(s['payback_months'], 'ヶ月')} | "
                f"{be_str} | {flag_str} |"
            )

    return 1 if overall_status == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
