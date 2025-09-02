# SWTT-2025 🏯複雑空城、決戦の時

Snowflake World Tour 2025 コミュニティイベント用ゲームアプリケーション

## 📋 概要

- **参加者数**: 240名 / 24卓（いろは形式チーム名）
- **問題数**: 8問 + 最終問題
- **実施時間**: 40-50分
- **テーマ**: 鬼滅の刃風「複雑空城、決戦の時」

## 🚀 ローカル環境での実行

### 環境構築
```bash
python3.10 -m venv swtt
source swtt/bin/activate  # Linux/Mac
# swtt\Scripts\activate  # Windows

pip install -r requirements.txt
```

### アプリ起動
```bash
streamlit run app.py
```

## 🎯 問題構成

1. **q1_history** - ⌛️過去忘却の鬼 ~ 歴史の呼吸 ~
2. **q2_icon** - 🧩不規則の鬼 ~ 判別の呼吸 ~
3. **q3_marketplace** - 🧭混迷の鬼 ~ 法則の呼吸 ~
4. **q4_arunashi** - 🔍️真偽の鬼 ~ 見極めの呼吸 ~
5. **q5_aisql** - 🤖機械の鬼 ~ AI SQLの呼吸 ~
6. **q6_streamlit** - ⚡️疾風の鬼 ~ Streamlitの呼吸 ~
7. **q7_community** - 🌊波紋の鬼 ~ コミュニティの呼吸 ~
8. **q8_spcs** - 🔥炎の鬼 ~ SPCSの呼吸 ~

## 🆕 新機能

- **半数完了による自動クローズ**: 12チーム完了で問題クローズ
- **問題自由選択**: 1〜8問を任意の順序で挑戦可能
- **リアルタイム進捗**: 各問題の完了チーム数を表示
- **鬼画像表示**: 各問題に対応した鬼の画像表示

## 📁 ディレクトリ構造

```
SWTT-2025/
├── app.py                          # メインアプリ
├── pages/
│   ├── 01_normal_problems.py       # 問題選択画面
│   ├── 02_final_problems.py        # 最終問題
│   ├── 03_aggregate_results.py     # 結果集計
│   ├── normal_problems/            # 個別問題
│   │   ├── q1_history.py
│   │   ├── q2_icon.py
│   │   ├── ...
│   │   └── q8_spcs.py
│   └── common/images/demons/       # 鬼画像
├── utils/
│   ├── utils.py                    # コアユーティリティ
│   ├── designs.py                  # デザイン・CSS
│   └── attempt_limiter.py          # 試行回数制限
└── requirements.txt
```