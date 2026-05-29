# インク線画データセット生成ツール

ノイズ除去モデル用のHR（高解像度）画像データセットを生成するPythonツール。
デジタルインク画（ブラシストロークの筆圧・掠れ・交差部のインク溜まり）をシミュレートした線画を合成します。

## 環境セットアップ

Python 3.11 以上を推奨します。

```bash
# 仮想環境の作成
python3 -m venv .venv

# 仮想環境を有効化
source .venv/bin/activate

# 依存パッケージのインストール
pip install -r requirements.txt
```

### pycairo のインストールについて

Linux では `libcairo2-dev` が必要な場合があります。

```bash
sudo apt install libcairo2-dev pkg-config python3-dev
```

## 使い方

```bash
# デフォルト設定で実行（./output に10枚生成）
python main.py

# 設定ファイルを指定
python main.py --options settings.json

# CLIオプションでオーバーライド
python main.py --output-dir ./out --count 50 --size 1024 --seed 42
```

### CLIオプション

| オプション | 説明 |
|---|---|
| `--options` | 設定JSONファイルのパス |
| `--output-dir` | 出力ディレクトリ |
| `--count` | 生成枚数 |
| `--size` | 画像サイズ（正方形、px） |
| `--seed` | 乱数シード（省略時はランダム） |
| `--metadata` | 各画像と同名のJSONメタデータを出力 |
| `--modules` | 使用するモジュールID（スペース区切り） |
| `--max-modules` | 1枚あたりの最大モジュール適用数 |

## 詳細仕様

- [実装仕様書](docs/ink_dataset_generator_spec.md)
- [実装計画](docs/implementation_plan.md)

## ライセンス

MIT
