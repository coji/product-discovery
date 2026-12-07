# product-discovery

アジャイルソフトウェア開発における **Product Discovery（何を作れば儲かり、市場で勝てるかを見つける工程）** のための Agent Skill パッケージです。

English summary: An Agent Skill pack for Product Discovery. Built for POs, engineers acting as POs, and solopreneurs who want to kill bad ideas before building and find a winning wedge backed by evidence and unit economics.

## なぜこれを作ったか

モデル能力と開発ハーネスの向上によって、ソフトウェアビジネスのボトルネックは「開発（Delivery）」から「企画（Discovery）」へ移りました。
AI にそのまま企画を相談すると、見た目は立派だが誰も買わない **戦略スロップ** が出がちです。

`product-discovery` は、Cursor の `pstack` の構造（単一 Router + Playbook + Principle の遅延読み込み）をベースに、次の3つを AI に守らせます。

1. **開発の前に殺す（Kill Before Build）**: 迎合せず、Steelman で補強したうえで致命的な前提の穴と Kill criteria を突く。
2. **現実と数字で語る**: 推測の前に一次情報を取りに行き、すべての主張に `[一次事実]` `[推計]` `[仮説]` ラベルを付ける。KPI 試算は `unit_econ.py` で悲観シナリオの感度分析まで機械計算する。
3. **重たい企画書ではなく、次の1イテレーションへ繋ぐ**: 1週間以内に白黒つく **最小検証実験** と、検証後にそのまま開発エージェントへ渡せる **最初の1イテレーション用ブリーフ** を出力する。

## 構造

入口は **`/product-discovery`** の1つだけです。引数で目的・対象・手札・制約を自由に渡すと、局面に応じて4冊の Playbook から1冊だけを開き、必要な局面で5つの物理法則（Principle）を全文読み込みます。

- **Router**: `/product-discovery` (`skills/product-discovery/SKILL.md`)
- **4つの Playbook（意思決定フェーズ）**:
  - `explore`: 白紙・種から筋の違う3つの Bet を並列生成して1つに絞る
  - `diagnose`: 既存プロダクトの伸び悩みから中核ボトルネック1点を特定する
  - `stress-test`: すでにある企画案を「作る前に殺す」（GO / SHRINK / KILL 判定）
  - `decide`: 実験・ヒアリング結果を持ち帰り Persevere / Pivot / Kill を決める
- **5つの物理法則（Principle）**:
  - `principle-where-to-win`（三枝式セグメンテーション × ランチェスター弱者の戦略・オセロ）
  - `principle-why-buy-now`（UX 5分間の選択シーン × 森岡式 認知・配荷・選好・想起集合）
  - `principle-break-the-trap`（TOC 現状ツリー・中核制約・副作用 × 濱口式バイアス打破）
  - `principle-math-of-winning`（冨山式 KPI 分解 × ベースレート × `unit_econ.py` 感度分析）
  - `principle-kill-before-build`（Steelman × `somosomo` 5つの問い × Pre-mortem × 上位20%仮定抽出）
- **同梱スクリプト（Python 3 標準ライブラリのみ）**:
  - `skills/product-discovery/scripts/unit_econ.py`: LTV/CAC・回収月数・損益分岐顧客数と3つの悲観シナリオを計算
  - `skills/product-discovery/scripts/lint_bet.py`: 抽象スロップ語彙・証拠ラベル漏れ・現状維持代替案欠落・Kill criteria 欠落を検知

## インストール

### skills CLI（Claude Code / Cursor / Codex 等）

```bash
npx skills add coji/product-discovery
```

### OpenSkills

```bash
npx openskills install coji/product-discovery
npx openskills sync
```

### Cursor プラグイン / Claude Code プラグイン

```text
/plugin marketplace add coji/product-discovery
/plugin install product-discovery@product-discovery
```

## 使い方

`/product-discovery` の後ろに、目的・対象サービス・手札・制約などをそのまま自由に書いて渡します。モード名（`explore` / `diagnose` / `stress-test` / `decide`）は省略しても自動判定されます。

```text
/product-discovery 個人開発（ソロプレナー）で1〜2週間でMVPを作れる。フリーランス向けの請求書・経費管理アプリ（月額980円）で勝てる切り口を探したい。
```

```text
/product-discovery diagnose 無料登録から初回利用完了が18%、完了後の有料転換が22%、月次解約率3.5%。Slack連携・AIチャット・権限管理のどれから作るべき？
```

```text
/product-discovery stress-test 既存顧客800社の中小製造業向けに、月額5万円のAI離職予兆SaaSを3ヶ月・開発2名で立ち上げたい。勝てるか叩いてほしい。
```

リポジトリ内で継続運用する場合は、プロジェクト直下に `discovery/bet.yaml` と `discovery/log.tsv` が作られ、実験結果を持ち帰って `/product-discovery decide ...` で次の判断へ繋げられます。

## 検証とテスト

```bash
./dev/check-skill.sh
```

`evals/cases/` に4つのベンチマークお題（既存企業新規・ソロプレナー0→1・既存プロダクト診断・迎合禁止の罠お題）、`evals/rubric.md` に5軸10点満点のブラインド評価ルーブリックを同梱しています。

## License

MIT
