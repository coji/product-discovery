# Playbook: decide（実験結果から Persevere / Pivot / Kill を決める）

## 前置き

これまでかけた時間やコード（サンクコスト）を判断材料に入れない。
事前に置いた Kill criteria と、今回持ち帰った一次事実（顧客の行動・支払い・離脱）だけを突き合わせて決める。

## 手順

1. **事前の仮説と今回の一次事実を並べる**
   - `discovery/bet.yaml` と `discovery/log.tsv` があれば読み込む（なければユーザーから事前仮説と実験結果を聞き取る）。
   - 「顧客が言ったこと（リップサービス）」と「顧客が実際にやったこと（支払った・登録した・時間を使った・紹介した）」を厳密に分離する。

2. **Kill criteria と前提の成否を判定する**
   - `principle-kill-before-build` と `principle-why-buy-now` を全文読む。
   - 各仮定を `VERIFIED`（行動で裏付いた）/ `FALSIFIED`（反証された）/ `INCONCLUSIVE`（測定不備）に分ける。`INCONCLUSIVE` を合格扱いしない。

3. **継続・ピボット・撤退を判定し、ピボット先を1つに絞る**
   - **Persevere（継続・開発へ進む）**: 致命的仮定が行動で裏付いた場合。最初の1イテレーションで実装すべき最小スコープと成功指標を固定する。
   - **Pivot（前提を切り替える）**: 同じ前提で2回連続外れたら、`principle-break-the-trap` と `principle-where-to-win` を全文読み、小手先のUI修正ではなく「セグメント・選択シーン・配荷・課金単位」のどれか1軸を切り替える。
   - **Kill（撤退）**: Kill criteria に抵触し、別軸の勝算も立たない場合は撤退を宣言し、得られた一次事実（学び）を3行で資産化する。

4. **台帳を更新し、次の1イテレーションまたは次実験を確定する**
   - `discovery/log.tsv` に今回の判定・根拠・学びを追記し、`discovery/bet.yaml` を更新する。
   - 数値前提が変わった場合は `./scripts/unit_econ.py` を再実行する。

## Reply

次の順で簡潔に返す。

1. 判定（`PERSEVERE` / `PIVOT` / `KILL`）と1行理由
2. 仮定ごとの結果表（仮定 / 行動の一次事実 / 判定）
3. 次の1手（Persevere なら開発へ渡す1イテレーション用ブリーフ、Pivot なら切り替える1軸と次の最小実験、Kill なら残す学び3行）
4. 台帳更新内容と適用した Principle
